from ulid import ULID

from app.exceptions import MissingValueException, ResourceConflictException
from app.models.menu_item import MenuItem
from app.repositories.menu_item import menu_items
from app.repositories.repo import UniqueError
from app.services import menu as menu_service
from app.services.utils import maybe_ulid

# make sure other fields are *not* updateable
UPDATEABLE = {"name", "price", "is_active"}


def list_menu_items(menu_id: ULID | str, include_inactive=bool) -> list[MenuItem]:
    if include_inactive:
        return menu_items.select(menu_id=menu_id)
    return menu_items.select(menu_id=menu_id, is_active=True)


def list_restaurant_items(
    restaurant_id: ULID | str, include_inactive=bool
) -> list[MenuItem]:
    if include_inactive:
        return menu_items.select(restaurant_id=restaurant_id)
    return menu_items.select(restaurant_id=restaurant_id, is_active=True)


def get_menu_item(menu_item_id: ULID | str) -> MenuItem:
    try:
        return menu_items.unique(id=menu_item_id)
    except UniqueError:
        raise MissingValueException("The given menu item does not exist")


def get_restaurant_menu_item(restaurant_id: ULID | str, menu_item_id: ULID | str):
    item = get_menu_item(menu_item_id)
    if item.restaurant_id != maybe_ulid(restaurant_id):
        raise MissingValueException("menu item not found in the given restaurant")
    return item


def create_menu_item(menu_id: ULID | str, name: str, price: float) -> MenuItem:
    menu = menu_service.get_menu_by_id(menu_id)
    return menu_items.create(
        menu_id=menu.id,
        restaurant_id=menu.restaurant_id,
        name=name,
        price=price,
        is_active=True,
    )


def update_menu_item(menu_item_id: ULID | str, changes: dict) -> MenuItem:
    item = get_menu_item(menu_item_id)
    changes = {k: v for k, v in changes.items() if v is not None}
    # verify changing the fields
    if bad := set(changes) - UPDATEABLE:
        raise ResourceConflictException(f"following fields failed: {sorted(bad)}")
    return menu_items.update(id=item.id, **changes)


"""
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
 """


def set_menu_item_active(menu_item_id: ULID | str, is_active: bool) -> MenuItem:
    item = get_menu_item(menu_item_id)
    if item.is_active == is_active:
        return item
    return menu_items.update(id=item.id, is_active=is_active)


def deactivate_menu_item(menu_item_id: ULID | str) -> MenuItem:
    return set_menu_item_active(menu_item_id, False)


def activate_menu_item(menu_item_id: ULID | str) -> MenuItem:
    return set_menu_item_active(menu_item_id, True)


def move_menu_item(menu_item_id: ULID | str, target_menu_id: ULID | str) -> MenuItem:
    item = get_menu_item(menu_item_id)
    target = menu_service.get_menu_by_id(target_menu_id)
    if target.restaurant_id != item.restaurant_id:
        raise ResourceConflictException("cannot move an item to another restaurant")
    if item.menu_id == target.id:
        return item
    return menu_items.update(id=item.id, menu_id=target.id)
