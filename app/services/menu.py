from ulid import ULID

from app.exceptions import MissingValueException
from app.models.menu import Menu
from app.repositories.menu import menus
from app.repositories.repo import UniqueError
from app.services.restaurant import find_restaurant_by_id


def list_restaurant_menus(restaurant_id: ULID | str) -> list[Menu]:
    return menus.select(restaurant_id=restaurant_id)


def create_menu(restaurant_id: ULID, name: str) -> Menu:
    restaurant = find_restaurant_by_id(restaurant_id)
    return menus.create(restaurant_id=restaurant.id, name=name)


def deactivate_menu(menu_id: ULID | str) -> Menu:
    return menus.update(is_active=False)


def get_menu_by_id(menu_id: ULID | str) -> Menu:
    try:
        return menus.unique(id=menu_id)
    except UniqueError:
        raise MissingValueException("selected menu does not exist")


def update_menu(menu_id: ULID | str, updates: dict) -> Menu:
    return menus.update(id=menu_id, **updates)
