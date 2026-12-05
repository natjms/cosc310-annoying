from ulid import ULID

from app.services import menu as menu_service
from app.services import menu_item as menu_item_service
from app.services import restaurant as restaurant_service


def recursively_set_menu_activity(menu_id: ULID, is_active: bool) -> None:
    menu = menu_service.get_menu_by_id(menu_id)
    menu_items = menu_item_service.list_menu_items(menu.id, include_inactive=True)

    for menu_item in menu_items:
        menu_item_service.set_menu_item_active(menu_item.id, is_active)

    menu_service.set_menu_active(menu.id, is_active)


def recursively_set_restaurant_activity(restaurant_id: ULID, is_active: bool) -> None:
    restaurant = restaurant_service.find_restaurant_by_id(restaurant_id)
    menus = menu_service.list_restaurant_menus(restaurant_id, include_inactive=True)

    for menu in menus:
        recursively_set_menu_activity(menu.id, is_active)

    restaurant_service.set_restaurant_active(restaurant.id, is_active)


def recursively_deactivate_menu(menu_id: ULID) -> None:
    recursively_set_menu_activity(menu_id, False)


def recursively_activate_menu(menu_id: ULID) -> None:
    recursively_set_menu_activity(menu_id, True)


def recursively_deactivate_restaurant(restaurant_id: ULID) -> None:
    recursively_set_restaurant_activity(restaurant_id, False)


def recursively_activate_restaurant(restaurant_id: ULID) -> None:
    recursively_set_restaurant_activity(restaurant_id, True)
