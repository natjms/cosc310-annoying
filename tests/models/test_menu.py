import pytest
from pydantic import ValidationError
from ulid import ULID

from app.models.menu import Menu
from app.models.menu_item import MenuItem


def test_menu_valid_with_items():
    menu_id = ULID()
    restaurant_id = ULID()

    menu = Menu(
        id=menu_id,
        restaurant_id=restaurant_id,
        name="Lunch Menu",
    )

    assert menu.restaurant_id == restaurant_id
    assert menu.id == menu_id
    assert menu.is_active is True


def test_menu_invalid_items_nested():
    with pytest.raises(ValidationError):
        Menu(id=ULID(), name="Incorrect Menu")


# the old dict should be caught
def test_menu_ignores_legacy_dict():
    menu = Menu(
        id=ULID(),
        restaurant_id=ULID(),
        name="Old Menu",
        items={ULID(): {"id": ULID(), "name": "Burgerest Burger", "price": 5.0}},
    )
    assert not hasattr(menu, "items")
