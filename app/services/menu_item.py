from ulid import ULID

from app.exceptions import MissingValueException
from app.models.menu import Menu
from app.models.menu_item import MenuItem
from app.repositories.menu import menus
from app.repositories.repo import UniqueError

from .utils import maybe_ulid


def get_all_menu_items(menu_id: str) -> list[MenuItem]:
    try:
        menu = menus.unique(id=menu_id)
        return [item for item in menu.items.values()]
    except UniqueError:
        raise MissingValueException("The requested menu does not exist")


def get_menu_item_by_id(menu_id: str, menu_item_id: str | ULID) -> MenuItem:
    try:
        menu = menus.unique(id=menu_id)
        menu_item = menu.items[maybe_ulid(menu_item_id)]
        return menu_item
    except UniqueError:
        raise MissingValueException("The requested menu does not exist")
    except KeyError:
        raise MissingValueException("Menu item cannot be found")


def update_menu_item_by_id(
    menu_id: str, menu_item_id: str, menu_item_overwrite: dict
) -> MenuItem:
    menu_item_overwrite = {
        k: v for k, v in menu_item_overwrite.items() if v is not None
    }
    try:
        menu = menus.unique(id=menu_id)
        updated_menu_items = menu.items

        updated_item = {
            **menu.items[maybe_ulid(menu_item_id)].model_dump(),
            **menu_item_overwrite,
        }
        updated_menu_items[maybe_ulid(menu_item_id)] = MenuItem(**updated_item)

        return menus.update(id=menu_id, items=updated_menu_items).items[
            maybe_ulid(menu_item_id)
        ]

    except KeyError:
        raise MissingValueException("Menu item cannot be found")
    except UniqueError:
        raise MissingValueException("The requested menu does not exist")


def create_menu_item(menu_id: str, name: str, price: float) -> MenuItem:
    try:
        menu = menus.unique(id=menu_id)
        updated_menu_items = menu.items
        new_id = ULID()

        updated_menu_items[new_id] = MenuItem(
            name=name, price=price, id=new_id, is_active=True
        )
        return menus.update(id=menu_id, items=updated_menu_items).items[new_id]
    except UniqueError:
        raise MissingValueException("The requested menu does not exist")


def delete_menu_item(menu_id: str, menu_item_id: str) -> None:
    try:
        menu = menus.unique(id=menu_id)
        updated_menu_items = menu.items

        item_ulid = maybe_ulid(menu_item_id)

        if item_ulid in updated_menu_items:
            del updated_menu_items[item_ulid]
            menus.update(id=menu_id, items=updated_menu_items)
        else:
            raise MissingValueException("menu item not found in this menu")

    except UniqueError:
        raise MissingValueException("Menu doesn't exist")
    except KeyError:
        raise MissingValueException("Menu item can't be found")


def deactivate_menu_item(menu_id: str, menu_item_id: str) -> None:
    try:
        menu = menus.unique(id=menu_id)
        updated_menu_items = menu.items

        item_ulid = maybe_ulid(menu_item_id)
        item = updated_menu_items[item_ulid]

        if item_ulid in updated_menu_items:
            updated_menu_items[item_ulid] = MenuItem(
                **{**item.model_dump(), "is_active": False}
            )
            menus.update(id=menu_id, items=updated_menu_items)
        else:
            raise MissingValueException("Menu item not found in this menu")

    except UniqueError:
        raise MissingValueException("Menu doesn't exist")
    except KeyError:
        raise MissingValueException("Menu item can't be found")


def find_item_in_restaurant(
    restaurant_id: ULID, menu_item_id: ULID
) -> tuple[Menu, MenuItem] | None:
    restaurant_menus = menus.select(restaurant_id=restaurant_id)
    target_menu = None
    for m in restaurant_menus:
        if menu_item_id in m.items:
            return m, m.items[menu_item_id]
    return None
