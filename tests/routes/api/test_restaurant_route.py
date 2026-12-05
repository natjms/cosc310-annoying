import pytest
from ulid import ULID

from app.exceptions import MissingValueException
from app.services import menu as menu_service
from app.services import menu_item as menu_item_service


def test_cannot_get_nonexistent_restaurant(client):
    response = client.get(f"/api/restaurants/{ULID()}")
    assert response.status_code == 404


def test_create_and_retrieve_restaurant(client, full_restaurant):
    create_response = client.post(
        "/api/restaurants/",
        headers={
            "Content-Type": "application/json",
            "X-Token": full_restaurant["session"].token,
        },
        json={
            "owner_id": str(full_restaurant["user"].id),
            "name": "Created Restaurant",
            "address": "123 Address Street",
        },
    )

    assert create_response.status_code == 201
    new_restaurant_id = create_response.json()["id"]

    retrieve_response = client.get(f"/api/restaurants/{new_restaurant_id}")
    assert retrieve_response.json()["name"] == "Created Restaurant"


def test_attempt_to_create_restaurant_with_fake_user(client, full_restaurant):
    create_response = client.post(
        "/api/restaurants/",
        headers={
            "Content-Type": "application/json",
            "X-Token": full_restaurant["session"].token,
        },
        json={
            "owner_id": str(ULID()),
            "name": "Created Restaurant",
            "address": "123 Address Street",
        },
    )

    assert create_response.status_code == 404


def test_update_restaurant(client, full_restaurant):
    update_response = client.patch(
        f"/api/restaurants/{full_restaurant['restaurant'].id}",
        headers={
            "Content-Type": "application/json",
            "X-Token": full_restaurant["session"].token,
        },
        json={"name": "Updated Restaurant"},
    )

    assert update_response.status_code == 200

    retrieve_response = client.get(
        f"/api/restaurants/{full_restaurant['restaurant'].id}"
    )
    assert retrieve_response.json()["name"] == "Updated Restaurant"


def test_deactivate_activate(client, full_restaurant):
    response = client.post(
        f"/api/restaurants/{full_restaurant['restaurant'].id}/deactivate",
        headers={"X-Token": full_restaurant["session"].token},
    )

    assert response.status_code == 204

    assert (
        len(menu_service.list_restaurant_menus(full_restaurant["restaurant"].id)) == 0
    )
    menu = menu_service.list_restaurant_menus(
        full_restaurant["restaurant"].id, include_inactive=True
    )[0]
    assert not menu.is_active

    response = client.post(
        f"/api/restaurants/{full_restaurant['restaurant'].id}/activate",
        headers={"X-Token": full_restaurant["session"].token},
    )

    assert response.status_code == 204

    assert len(menu_service.list_restaurant_menus(full_restaurant["restaurant"].id)) > 0
    menu = menu_service.list_restaurant_menus(full_restaurant["restaurant"].id)[0]
    assert menu.is_active
