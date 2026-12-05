import pytest
from fastapi import status
from ulid import ULID

from app.exceptions import ConstraintViolationException, MissingValueException
from app.services import cart as cart_service
from app.services import menu_item as menu_item_service


def test_checkout(client, full_restaurant, customer):
    menu_item_id = full_restaurant["menu_items"][0].id
    response = client.post(
        f"/api/carts/activate?restaurant_id={full_restaurant['restaurant'].id}",
        headers={"X-Token": customer["session"].token},
    )
    assert response.status_code == status.HTTP_200_OK

    response = client.post(
        "/api/carts/add",
        headers={"X-Token": customer["session"].token},
        json={"menu_item_id": str(full_restaurant["menu_items"][0].id), "quantity": 2},
    )
    assert response.status_code == status.HTTP_201_CREATED

    response = client.post(
        "/api/fulfillment/checkout", headers={"X-Token": customer["session"].token}
    )
    assert response.status_code == status.HTTP_201_CREATED

    response_body = response.json()
    assert any(
        item["menu_item_id"] == str(menu_item_id)
        for item in response_body["items"].values()
    )


def test_checkout_with_deactivated_menu_item_fails(client, full_restaurant, customer):
    menu_item_id = full_restaurant["menu_items"][0].id
    response = client.post(
        f"/api/carts/activate?restaurant_id={full_restaurant['restaurant'].id}",
        headers={"X-Token": customer["session"].token},
    )
    assert response.status_code == status.HTTP_200_OK

    response = client.post(
        "/api/carts/add",
        headers={"X-Token": customer["session"].token},
        json={"menu_item_id": str(full_restaurant["menu_items"][0].id), "quantity": 2},
    )
    assert response.status_code == status.HTTP_201_CREATED

    menu_item_service.deactivate_menu_item(full_restaurant["menu_items"][0].id)

    response = client.post(
        "/api/fulfillment/checkout", headers={"X-Token": customer["session"].token}
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST

def test_deactivate_menu_item_after_checkout_is_harmless(client, full_restaurant, customer):
    menu_item_id = full_restaurant["menu_items"][0].id
    client.post(
        f"/api/carts/activate?restaurant_id={full_restaurant['restaurant'].id}",
        headers={"X-Token": customer["session"].token},
    )

    client.post(
        "/api/carts/add",
        headers={"X-Token": customer["session"].token},
        json={"menu_item_id": str(full_restaurant["menu_items"][0].id), "quantity": 2},
    )

    response = client.post(
        "/api/fulfillment/checkout/", headers={"X-Token": customer["session"].token}
    )

    menu_item_service.deactivate_menu_item(full_restaurant["menu_items"][0].id)

    order_response = client.get(
        f"/api/orders/{response.json()['id']}",
        headers={"X-Token": customer["session"].token},
    )

    assert list(order_response.json()["items"].values())[0]["name_at_order_time"] \
        == full_restaurant["menu_items"][0].name

def test_checkout_with_empty_cart_fails(client, full_restaurant, customer):
    menu_item_id = full_restaurant["menu_items"][0].id
    response = client.post(
        f"/api/carts/activate?restaurant_id={full_restaurant['restaurant'].id}",
        headers={"X-Token": customer["session"].token},
    )
    assert response.status_code == status.HTTP_200_OK

    response = client.post(
        "/api/fulfillment/checkout/", headers={"X-Token": customer["session"].token}
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_checkout_uses_latest_price(client, full_restaurant, customer):
    menu_item_id = full_restaurant["menu_items"][0].id
    updated_price = 1_000_000

    response = client.post(
        f"/api/carts/activate?restaurant_id={full_restaurant['restaurant'].id}",
        headers={"X-Token": customer["session"].token},
    )
    assert response.status_code == status.HTTP_200_OK

    response = client.post(
        "/api/carts/add",
        headers={"X-Token": customer["session"].token},
        json={"menu_item_id": str(full_restaurant["menu_items"][0].id), "quantity": 1},
    )
    assert response.status_code == status.HTTP_201_CREATED

    menu_item_service.update_menu_item(
        full_restaurant["menu_items"][0].id,
        {"price": updated_price},
    )

    response = client.post(
        "/api/fulfillment/checkout", headers={"X-Token": customer["session"].token}
    )
    assert response.status_code == status.HTTP_201_CREATED
    assert response.json()["total_price"] >= updated_price
