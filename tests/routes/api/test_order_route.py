import pytest
from fastapi import status
from ulid import ULID

from app.exceptions import ConstraintViolationException, MissingValueException
from app.services import cart as cart_service
from app.services import menu_item as menu_item_service
from tests.conftest import Helpers


@pytest.fixture
def full_restaurant2(helpers):
    return helpers.mock_full_restaurant()


def test_get_all_customer_orders(client, full_checkout):
    response = client.get(
        "/api/orders/",
        headers={"X-Token": full_checkout["customer"]["session"].token},
    )

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 2
    assert response.json()[0]["id"] == str(full_checkout["orders"][0].id)


def test_get_all_restaurateur_orders(client, full_checkout):
    response = client.get(
        "/api/orders/restaurants/",
        headers={"X-Token": full_checkout["full_restaurant"]["session"].token},
    )

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 2
    assert response.json()[0]["id"] == str(full_checkout["orders"][0].id)


def test_get_restaurant_orders_from_someone_elses_restaurant(
    client, full_restaurant, full_restaurant2
):
    response = client.get(
        f"/api/orders/restaurants/{full_restaurant2['restaurant'].id}",
        headers={"X-Token": full_restaurant["session"].token},
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_get_order_as_order_creator(client, full_checkout):
    response = client.get(
        f"/api/orders/{full_checkout['orders'][0].id}",
        headers={"X-Token": full_checkout["customer"]["session"].token},
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["id"] == str(full_checkout["orders"][0].id)


def test_get_order_as_restaurant_owner(client, full_checkout):
    response = client.get(
        f"/api/orders/{full_checkout['orders'][0].id}",
        headers={"X-Token": full_checkout["full_restaurant"]["session"].token},
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["id"] == str(full_checkout["orders"][0].id)


def test_get_order_as_different_restaurant_owner(
    client, full_checkout, full_restaurant2
):
    response = client.get(
        f"/api/orders/{full_checkout['orders'][0].id}",
        headers={"X-Token": full_restaurant2["session"].token},
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_cancel_own_order(client, full_checkout):
    response = client.post(
        f"/api/orders/{full_checkout['orders'][0].id}/cancel",
        headers={"X-Token": full_checkout["customer"]["session"].token},
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["status"] == "cancelled"


def test_update_order_status(client, full_checkout):
    order_id = full_checkout["orders"][0].id
    headers = {"X-Token": full_checkout["full_restaurant"]["session"].token}
    for target_status in (
        "confirmed",
        "preparing",
        "ready",
        "out_for_delivery",
        "delivered",
    ):
        response = client.patch(
            f"/api/orders/{order_id}/status",
            headers=headers,
            json={"status": target_status},
        )
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["status"] == target_status


def test_changing_menu_item_price_doesnt_affect_order(client, full_checkout):
    updated_price = 1_000_000
    menu_item_service.update_menu_item(
        full_checkout["full_restaurant"]["menu_items"][0].id,
        {"price": updated_price},
    )

    response = client.get(
        f"/api/orders/{full_checkout['orders'][0].id}",
        headers={"X-Token": full_checkout["customer"]["session"].token},
    )

    assert not response.json()["total_price"] >= updated_price


def test_cannot_cancel_once_state_is_preparing(client, full_checkout):
    order_id = full_checkout["orders"][0].id
    headers = {"X-Token": full_checkout["full_restaurant"]["session"].token}
    for target_status in ("confirmed", "preparing"):
        response = client.patch(
            f"/api/orders/{order_id}/status",
            headers=headers,
            json={"status": target_status},
        )
        assert response.status_code == status.HTTP_200_OK

    response = client.post(
        f"/api/orders/{order_id}/cancel",
        headers={"X-Token": full_checkout["customer"]["session"].token},
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_can_cancel_before_state_is_preparing(client, full_checkout):
    order_id = full_checkout["orders"][0].id
    headers = {"X-Token": full_checkout["full_restaurant"]["session"].token}
    response = client.patch(
        f"/api/orders/{order_id}/status",
        headers=headers,
        json={"status": "confirmed"},
    )
    assert response.status_code == status.HTTP_200_OK

    response = client.post(
        f"/api/orders/{order_id}/cancel",
        headers={"X-Token": full_checkout["customer"]["session"].token},
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["status"] == "cancelled"


def test_cannot_skip_states(client, full_checkout):
    order_id = full_checkout["orders"][0].id
    headers = {"X-Token": full_checkout["full_restaurant"]["session"].token}
    response = client.patch(
        f"/api/orders/{order_id}/status",
        headers=headers,
        json={"status": "delivered"},
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_other_customer_cannot_change_order(client, full_checkout):
    other_customer = Helpers.mock_user_and_session("customer")
    order_id = full_checkout["orders"][0].id
    headers = {"X-Token": other_customer["session"].token}
    response = client.patch(
        f"/api/orders/{order_id}/status",
        headers=headers,
        json={"status": "confirmed"},
    )
    assert response.status_code == status.HTTP_403_FORBIDDEN
