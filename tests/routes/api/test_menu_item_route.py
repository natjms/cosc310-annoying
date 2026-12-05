import pytest
from ulid import ULID

from app.services import menu_item as menu_item_service


def test_create_and_retrieve_single_menu_item(client, full_restaurant):
    response = client.post(
        f"/api/menu-items/?menu={full_restaurant['menu'].id}",
        headers={
            "Content-Type": "application/json",
            "X-Token": full_restaurant["session"].token,
        },
        json={"name": "Test Item", "price": 5.00},
    )
    created_menu_item = response.json()

    assert response.status_code == 201

    response = client.get(
        f"/api/menu-items/{created_menu_item['id']}?menu={full_restaurant['menu'].id}"
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Test Item"


def test_create_with_missing_data(client, full_restaurant):
    response = client.post(
        f"/api/menu-items/?menu={full_restaurant['menu'].id}",
        headers={
            "Content-Type": "application/json",
            "X-Token": full_restaurant["session"].token,
        },
        json={
            "name": "Test Item",
        },
    )

    assert response.status_code == 422


def test_retrieve_all_missing_menu_returns_404(client, full_restaurant):

    response = client.get(f"/api/menu-items/{ULID()}")
    assert response.status_code == 404


def test_retrieve_single_missing_menu_returns_404(client, full_restaurant):
    response = client.get(f"/api/menu-items/?menu={ULID()}")
    assert response.status_code == 404


def test_update_menu_item(client, full_restaurant):
    update_response = client.patch(
        f"/api/menu-items/{full_restaurant['menu_items'][0].id}?menu={full_restaurant['menu'].id}",
        headers={
            "Content-Type": "application/json",
            "X-Token": full_restaurant["session"].token,
        },
        json={
            "name": "New title",
        },
    )

    assert update_response.status_code == 200

    response = client.get(
        f"/api/menu-items/{full_restaurant['menu_items'][0].id}?menu={full_restaurant['menu'].id}"
    )
    assert response.status_code == 200
    assert response.json()["name"] == "New title"


def test_update_menu_item_with_invalid_price(client, full_restaurant):
    update_response = client.patch(
        f"/api/menu-items/{full_restaurant['menu_items'][0].id}?menu={full_restaurant['menu'].id}",
        headers={
            "Content-Type": "application/json",
            "X-Token": full_restaurant["session"].token,
        },
        json={
            "price": -5.00,
        },
    )

    assert update_response.status_code == 422


def test_update_menu_item_with_empty_string_is_idempotent(client, full_restaurant):

    update_response = client.patch(
        f"/api/menu-items/{full_restaurant['menu_items'][0].id}?menu={full_restaurant['menu'].id}",
        headers={
            "Content-Type": "application/json",
            "X-Token": full_restaurant["session"].token,
        },
        json={
            "name": "",
        },
    )

    assert update_response.status_code == 200

    retrieve_response = client.get(
        f"/api/menu-items/{full_restaurant['menu_items'][0].id}?menu={full_restaurant['menu'].id}"
    )
    assert retrieve_response.json()["name"] == full_restaurant["menu_items"][0].name


def test_deactivate_activate(client, full_restaurant):
    response = client.post(
        f"/api/menu-items/{full_restaurant['menu_items'][0].id}/deactivate",
        headers={"X-Token": full_restaurant["session"].token},
    )

    assert response.status_code == 204
    assert not menu_item_service.get_menu_item(
        full_restaurant["menu_items"][0].id
    ).is_active

    response = client.post(
        f"/api/menu-items/{full_restaurant['menu_items'][0].id}/activate",
        headers={"X-Token": full_restaurant["session"].token},
    )

    assert response.status_code == 204
    assert menu_item_service.get_menu_item(
        full_restaurant["menu_items"][0].id
    ).is_active
