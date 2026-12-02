import pytest
from fastapi import status
from fastapi.testclient import TestClient
from ulid import ULID

from app import app
from app.exceptions import ConstraintViolationException, MissingValueException
from app.services import cart as cart_service
from app.services import menu_item as menu_item_service

client = TestClient(app)


@pytest.fixture
def full_restaurant2(helpers):
    return helpers.mock_full_restaurant()


def test_get_all_customer_orders(full_checkout):
    response = client.get(
        "/api/orders/",
        headers={"X-Token": full_checkout["customer"]["session"].token},
    )

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 2
    assert response.json()[0]["id"] == str(full_checkout["orders"][0].id)


def test_get_all_restaurateur_orders(full_checkout):
    response = client.get(
        "/api/orders/restaurants/",
        headers={"X-Token": full_checkout["full_restaurant"]["session"].token},
    )

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 2
    assert response.json()[0]["id"] == str(full_checkout["orders"][0].id)


def test_get_restaurant_orders_from_someone_elses_restaurant(
    full_restaurant, full_restaurant2
):
    response = client.get(
        f"/api/orders/restaurants/{full_restaurant2['restaurant'].id}",
        headers={"X-Token": full_restaurant["session"].token},
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_get_order_as_order_creator(full_checkout):
    response = client.get(
        f"/api/orders/{full_checkout['orders'][0].id}",
        headers={"X-Token": full_checkout["customer"]["session"].token},
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["id"] == str(full_checkout["orders"][0].id)


def test_get_order_as_restaurant_owner(full_checkout):
    response = client.get(
        f"/api/orders/{full_checkout['orders'][0].id}",
        headers={"X-Token": full_checkout["full_restaurant"]["session"].token},
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["id"] == str(full_checkout["orders"][0].id)


def test_get_order_as_different_restaurant_owner(full_checkout, full_restaurant2):
    response = client.get(
        f"/api/orders/{full_checkout['orders'][0].id}",
        headers={"X-Token": full_restaurant2["session"].token},
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_cancel_own_order(full_checkout):
    response = client.post(
        f"/api/orders/{full_checkout['orders'][0].id}/cancel",
        headers={"X-Token": full_checkout["customer"]["session"].token},
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["status"] == "cancelled"


def test_update_order_status(full_checkout):
    response = client.patch(
        f"/api/orders/{full_checkout['orders'][0].id}/status",
        headers={"X-Token": full_checkout["full_restaurant"]["session"].token},
        json={"status": "out_for_delivery"},
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["status"] == "out_for_delivery"


def test_changing_menu_item_price_doesnt_affect_order(full_checkout):
    updated_price = 1_000_000
    menu_item_service.update_menu_item_by_id(
        full_checkout["full_restaurant"]["menu"].id,
        full_checkout["full_restaurant"]["menu_items"][0].id,
        {"price": updated_price},
    )

    response = client.get(
        f"/api/orders/{full_checkout['orders'][0].id}",
        headers={"X-Token": full_checkout["customer"]["session"].token},
    )

    assert not response.json()["total_price"] >= updated_price
