import pytest
from ulid import ULID

from app.services import menu_item as menu_item_service


def test_create_and_retrieve_menu(client, full_restaurant):

    response = client.post(
        f"/api/menus/",
        headers={
            "Content-Type": "application/json",
            "X-Token": full_restaurant["session"].token,
        },
        json={
            "restaurant_id": str(full_restaurant["restaurant"].id),
            "name": "Test Menu",
        },
    )

    assert response.status_code == 201

    created_menu = response.json()
    response = client.get(f"/api/menus/{created_menu['id']}")


def test_deactivate_activate(client, full_restaurant):
    response = client.post(
        f"/api/menus/{full_restaurant['menu'].id}/deactivate",
        headers={"X-Token": full_restaurant["session"].token},
    )

    assert response.status_code == 204

    assert len(menu_item_service.list_menu_items(full_restaurant["menu"].id)) == 0
    menu_item = menu_item_service.list_menu_items(
        full_restaurant["menu"].id, include_inactive=True
    )[0]
    assert not menu_item.is_active

    response = client.post(
        f"/api/restaurants/{full_restaurant['restaurant'].id}/activate",
        headers={"X-Token": full_restaurant["session"].token},
    )

    assert response.status_code == 204

    assert len(menu_item_service.list_menu_items(full_restaurant["menu"].id)) > 0
    menu_item = menu_item_service.list_menu_items(
        full_restaurant["menu"].id, include_inactive=True
    )[0]
    assert menu_item.is_active
