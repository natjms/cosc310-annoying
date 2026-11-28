# nts: why is this file so sparse on raising errors?

from ulid import ULID

from app.exceptions import MissingValueException
from app.models.menu import Menu
from app.repositories.menu import menus
from app.repositories.repo import UniqueError
from app.repositories.restaurant import restaurants


def list_restaurant_menus(restaurant_id: ULID | str) -> list[Menu]:
    return menus.select(restaurant_id=restaurant_id)


# nts: probably hacky to do this by importing the restaurants repo
# the emphasis remains on making this function check
# if the restaurant exists so it doesnt
# blindly create menus for ghost restaurants
def create_menu(restaurant_id: ULID, name: str) -> Menu:
    try:
        restaurant = restaurants.unique(id=restaurant_id)
    except UniqueError:
        raise MissingValueException("no restaurant with the given ID exists")
    return menus.create(restaurant_id=restaurant_id, name=name)


# nts: this doesn't care for carts/orders
# which can summon ghost carts/orders
# they haunt you with a price
# but can't show you the actual items you ordered
# grim.
def annul_menu(menu_id: ULID | str) -> None:
    menus.delete(id=menu_id)


# nts: name should be changed;
# kept as delete for compatibility reasons
def delete_menu(menu_id: ULID | str) -> Menu:
    return menus.update(is_active=False)


def get_menu_by_id(menu_id: ULID | str) -> Menu:
    try:
        return menus.unique(id=menu_id)
    except UniqueError:
        raise MissingValueException("selected menu does not exist")


# nts:
# should this not do a check for None like the other update_whatever functions do
def update_menu(menu_id: ULID | str, updates: dict) -> Menu:
    return menus.update(id=menu_id, **updates)
