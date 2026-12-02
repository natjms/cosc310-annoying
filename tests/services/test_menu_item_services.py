import math

import pytest
from ulid import ULID

from app.exceptions import MissingValueException, ResourceConflictException
from app.services import menu as menu_service
from app.services import menu_item as menu_item_service


def test_get_restaurant_menu_item_rejects_wrong_restaurant(full_restaurant):
    created_menu_item = menu_item_service.create_menu_item(
        full_restaurant["menu"].id, "Test Item", 5.00
    )
    with pytest.raises(MissingValueException):
        menu_item_service.get_restaurant_menu_item(ULID(), created_menu_item.id)


def test_create_menu_item_and_get_by_id(full_restaurant):
    created_menu_item = menu_item_service.create_menu_item(
        full_restaurant["menu"].id, "Test Item", 5.00
    )
    retrieved_menu_item = menu_item_service.get_menu_item(created_menu_item.id)

    assert created_menu_item.id == retrieved_menu_item.id
    assert created_menu_item.name == retrieved_menu_item.name
    assert math.isclose(created_menu_item.price, retrieved_menu_item.price)


def test_cannot_get_menu_item_that_doesnt_exist(full_restaurant):
    with pytest.raises(MissingValueException):
        menu_item_service.get_menu_item(ULID())


def test_get_all_menu_items_actually_adds_items(full_restaurant):
    menu_id = full_restaurant["menu"].id
    before = menu_item_service.list_menu_items(menu_id)
    created = menu_item_service.create_menu_item(menu_id, "Test Item", 5.00)
    after = menu_item_service.list_menu_items(menu_id)

    assert len(after) == len(before) + 1
    assert created.id in [i.id for i in after]


def test_cannot_update_nonexistent_menu_item(full_restaurant):
    with pytest.raises(MissingValueException):
        menu_item_service.update_menu_item(ULID(), {})


def test_cannot_reparent_through_update(full_restaurant):
    created_menu_item = menu_item_service.create_menu_item(
        full_restaurant["menu"].id, "Test Item", 5.00
    )
    with pytest.raises(ResourceConflictException):
        menu_item_service.update_menu_item(created_menu_item.id, {"menu_id": ULID()})


def test_update_menu_item_price(full_restaurant):
    created_menu_item = menu_item_service.create_menu_item(
        full_restaurant["menu"].id, "Test Item", 5.00
    )
    updated_menu_item = menu_item_service.update_menu_item(
        created_menu_item.id, {"price": 6.00}
    )
    retrieved_menu_item = menu_item_service.get_menu_item(created_menu_item.id)

    assert math.isclose(updated_menu_item.price, retrieved_menu_item.price)
    assert not math.isclose(created_menu_item.price, retrieved_menu_item.price)
    assert math.isclose(retrieved_menu_item.price, 6.00)


def test_update_menu_item_name(full_restaurant):
    created_menu_item = menu_item_service.create_menu_item(
        full_restaurant["menu"].id, "Test Item", 5.00
    )
    updated_menu_item = menu_item_service.update_menu_item(
        created_menu_item.id, {"name": "New Name"}
    )
    retrieved_menu_item = menu_item_service.get_menu_item(created_menu_item.id)

    assert created_menu_item.name != retrieved_menu_item.name
    assert updated_menu_item.name == retrieved_menu_item.name
    assert retrieved_menu_item.name == "New Name"


def test_update_menu_item_name_and_price_at_once(full_restaurant):
    created_menu_item = menu_item_service.create_menu_item(
        full_restaurant["menu"].id, "Test Item", 5.00
    )
    updated_menu_item = menu_item_service.update_menu_item(
        created_menu_item.id, {"name": "New Name", "price": 6.00}
    )

    assert updated_menu_item.name == "New Name"
    assert math.isclose(updated_menu_item.price, 6.00)


def test_update_menu_item_with_empty_changeset_does_nothing(full_restaurant):
    created_menu_item = menu_item_service.create_menu_item(
        full_restaurant["menu"].id, "Test Item", 5.00
    )
    updated_menu_item = menu_item_service.update_menu_item(created_menu_item.id, {})

    assert updated_menu_item.name == "Test Item"
    assert math.isclose(updated_menu_item.price, 5.00)


def test_unknown_field_is_rejected(full_restaurant):
    created_menu_item = menu_item_service.create_menu_item(
        full_restaurant["menu"].id, "Test Item", 5.00
    )
    with pytest.raises(ResourceConflictException):
        menu_item_service.update_menu_item(created_menu_item.id, {"fake": "dummy"})


def test_deactivate_hides_from_list_but_can_still_lookup(full_restaurant):
    menu_id = full_restaurant["menu"].id
    created_menu_item = menu_item_service.create_menu_item(menu_id, "Test Item", 5.00)
    menu_item_service.deactivate_menu_item(created_menu_item.id)

    assert created_menu_item.id not in [
        i.id for i in menu_item_service.list_menu_items(menu_id)
    ]
    assert created_menu_item.id in [
        i.id for i in menu_item_service.list_menu_items(menu_id, include_inactive=True)
    ]
    assert menu_item_service.get_menu_item(created_menu_item.id).is_active is False


def test_activate_restores_item_in_list(full_restaurant):
    menu_id = full_restaurant["menu"].id
    created_menu_item = menu_item_service.create_menu_item(menu_id, "Test Item", 5.00)
    menu_item_service.deactivate_menu_item(created_menu_item.id)
    menu_item_service.activate_menu_item(created_menu_item.id)

    assert created_menu_item.id in [
        i.id for i in menu_item_service.list_menu_items(menu_id)
    ]


def test_move_item_works(full_restaurant):
    original_menu = full_restaurant["menu"]
    other_menu = menu_service.create_menu(original_menu.restaurant_id, "Menu 2")
    created_menu_item = menu_item_service.create_menu_item(
        original_menu.id, "Test Item", 5.00
    )

    moved_menu_item = menu_item_service.move_menu_item(
        created_menu_item.id, other_menu.id
    )

    assert moved_menu_item.menu_id == other_menu.id
    assert moved_menu_item.restaurant_id == original_menu.restaurant_id
    assert created_menu_item.id in [
        i.id for i in menu_item_service.list_menu_items(other_menu.id)
    ]
    assert created_menu_item.id not in [
        i.id for i in menu_item_service.list_menu_items(original_menu.id)
    ]
