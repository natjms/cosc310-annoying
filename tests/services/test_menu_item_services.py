import math

import pytest
from ulid import ULID

from app.exceptions import MissingValueException
from app.repositories import menu
from app.services import menu_item as menu_item_service


def test_get_menu_item_raises_for_nonexistant_menu_fails(full_restaurant):
    created_menu_item = menu_item_service.create_menu_item(
        full_restaurant["menu"].id, "Test Item", 5.00
    )
    with pytest.raises(MissingValueException):
        menu_item_service.get_menu_item_by_id(ULID(), created_menu_item.id)


def test_create_menu_item_and_get_by_id(full_restaurant):
    created_menu_item = menu_item_service.create_menu_item(
        full_restaurant["menu"].id, "Test Item", 5.00
    )
    retrieved_menu_item = menu_item_service.get_menu_item_by_id(
        full_restaurant["menu"].id, created_menu_item.id
    )

    assert created_menu_item.id == retrieved_menu_item.id
    assert created_menu_item.name == retrieved_menu_item.name
    assert math.isclose(created_menu_item.price, retrieved_menu_item.price)


def test_cannot_get_menu_item_that_doesnt_exist(full_restaurant):
    with pytest.raises(MissingValueException):
        menu_item_service.get_menu_item_by_id(full_restaurant["menu"].id, ULID())


def test_get_all_menu_items_actually_adds_items(full_restaurant):
    all_menu_items = menu_item_service.get_all_menu_items(full_restaurant["menu"].id)

    assert len(all_menu_items) == 3

    created_menu_item = menu_item_service.create_menu_item(
        full_restaurant["menu"].id, "Test Item", 5.00
    )
    all_menu_items = menu_item_service.get_all_menu_items(full_restaurant["menu"].id)

    assert len(all_menu_items) == 4
    assert all_menu_items[3].name == "Test Item"


def test_cannot_update_nonexistant_menu_item(full_restaurant):
    with pytest.raises(MissingValueException):
        menu_item_service.update_menu_item_by_id(full_restaurant["menu"].id, ULID(), {})


def test_cannot_update_menu_item_if_menu_doesnt_exist(full_restaurant):
    created_menu_item = menu_item_service.create_menu_item(
        full_restaurant["menu"].id, "Test Item", 5.00
    )
    with pytest.raises(MissingValueException):
        menu_item_service.update_menu_item_by_id(ULID(), created_menu_item.id, {})


def test_update_menu_item_price(full_restaurant):
    created_menu_item = menu_item_service.create_menu_item(
        full_restaurant["menu"].id, "Test Item", 5.00
    )
    updated_menu_item = menu_item_service.update_menu_item_by_id(
        full_restaurant["menu"].id, created_menu_item.id, {"price": 6.00}
    )
    retrieved_menu_item = menu_item_service.get_menu_item_by_id(
        full_restaurant["menu"].id, created_menu_item.id
    )

    assert math.isclose(updated_menu_item.price, retrieved_menu_item.price)
    assert not math.isclose(created_menu_item.price, retrieved_menu_item.price)
    assert math.isclose(retrieved_menu_item.price, 6.00)


def test_update_menu_item_name(full_restaurant):
    created_menu_item = menu_item_service.create_menu_item(
        full_restaurant["menu"].id, "Test Item", 5.00
    )
    updated_menu_item = menu_item_service.update_menu_item_by_id(
        full_restaurant["menu"].id, created_menu_item.id, {"name": "New title"}
    )
    retrieved_menu_item = menu_item_service.get_menu_item_by_id(
        full_restaurant["menu"].id, created_menu_item.id
    )

    assert created_menu_item.name != retrieved_menu_item.name
    assert updated_menu_item.name == retrieved_menu_item.name
    assert retrieved_menu_item.name == "New title"


def test_update_menu_item_name_and_price_at_once(full_restaurant):
    menu_item_patch = {
        "name": "New title",
        "price": 6.00,
    }

    created_menu_item = menu_item_service.create_menu_item(
        full_restaurant["menu"].id, "Test Item", 5.00
    )
    updated_menu_item = menu_item_service.update_menu_item_by_id(
        full_restaurant["menu"].id, created_menu_item.id, menu_item_patch
    )

    assert updated_menu_item.name == "New title"
    assert math.isclose(updated_menu_item.price, 6.00)


def test_update_menu_item_with_empty_changeset_does_nothing(full_restaurant):
    created_menu_item = menu_item_service.create_menu_item(
        full_restaurant["menu"].id, "Test Item", 5.00
    )
    updated_menu_item = menu_item_service.update_menu_item_by_id(
        full_restaurant["menu"].id, created_menu_item.id, {}
    )

    assert updated_menu_item.name == "Test Item"
    assert math.isclose(updated_menu_item.price, 5.00)


def test_add_fake_attribute_to_menu_item_does_nothing(full_restaurant):
    created_menu_item = menu_item_service.create_menu_item(
        full_restaurant["menu"].id, "Test Item", 5.00
    )
    menu_item_service.update_menu_item_by_id(
        full_restaurant["menu"].id, created_menu_item.id, {"fake": "parameter"}
    )
    retrieved_menu_item = menu_item_service.get_menu_item_by_id(
        full_restaurant["menu"].id, created_menu_item.id
    )

    with pytest.raises(AttributeError):
        _ = retrieved_menu_item.fake
