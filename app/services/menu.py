from ulid import ULID

from app.exceptions import MissingValueException
from app.models.menu import Menu
from app.repositories.menu import menus
from app.repositories.repo import UniqueError
from app.services.restaurant import find_restaurant_by_id


def list_restaurant_menus(
    restaurant_id: ULID, include_inactive: bool = False
) -> list[Menu]:
    if include_inactive:
        return menus.select(restaurant_id=restaurant_id)
    else:
        return menus.select(restaurant_id=restaurant_id, is_active=True)


def create_menu(restaurant_id: ULID, name: str) -> Menu:
    restaurant = find_restaurant_by_id(restaurant_id)
    return menus.create(restaurant_id=restaurant.id, name=name)


def set_menu_active(menu_id: ULID, is_active) -> Menu:
    menu = get_menu_by_id(menu_id)
    if is_active == menu.is_active:
        return menu
    return menus.update(id=menu_id, is_active=is_active)


def deactivate_menu(menu_id: ULID) -> Menu:
    return set_menu_active(menu_id, False)


def get_menu_by_id(menu_id: ULID) -> Menu:
    try:
        return menus.unique(id=menu_id)
    except UniqueError:
        raise MissingValueException("selected menu does not exist")


def update_menu(menu_id: ULID, updates: dict) -> Menu:
    return menus.update(id=menu_id, **updates)
