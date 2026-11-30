import datetime

from ulid import ULID

from app.exceptions import ConstraintViolationException, MissingValueException
from app.models.cart import Cart
from app.models.cart_item import CartItem
from app.repositories.cart import carts
from app.repositories.repo import UniqueError
from app.services import menu as menu_service
from app.services import menu_item as menu_item_service
from app.services import restaurant as restaurant_service

from .utils import maybe_ulid


def _utc_timestamp() -> int:
    return int(datetime.datetime.now(datetime.UTC).timestamp())


def get_or_create_cart(user_id: ULID, restaurant_id: ULID) -> Cart:
    """
    Get a user's cart for a restaurant. Every restaurant is considered to have
    an implicit cart. So, if the cart doesn't exist in the repo, an empty cart
    is created for it
    """
    try:
        return carts.unique(user_id=user_id, restaurant_id=restaurant_id)
    except UniqueError:
        return carts.create(
            user_id=user_id, restaurant_id=restaurant_id, updated_at=_utc_timestamp()
        )


def get_active_cart(user_id: ULID) -> Cart:
    """
    Return the user's active cart
    """

    active_carts = carts.select(
        user_id=user_id,
        is_active=True,
        _order_by="updated_at",
        _order_desc=True,
        _limit=1,
    )

    if not active_carts:
        raise MissingValueException("no active cart was found")

    return active_carts[0]


def activate_cart(user_id: ULID, restaurant_id: ULID) -> Cart:
    """
    Activate a user's cart, deactivating all other carts
    """
    user_carts = carts.select(user_id=user_id)
    restaurant = restaurant_service.find_restaurant_by_id(restaurant_id)
    for c in user_carts:
        if c.is_active:
            carts.update(id=c.id, is_active=False)
    target_cart = get_or_create_cart(user_id, restaurant_id)
    return carts.update(id=target_cart.id, is_active=True)


def add_item_to_cart(user_id: ULID, menu_item_id: ULID, quantity: int) -> Cart:
    """
    Add an item to the user's active cart
    """

    cart = get_active_cart(user_id)

    # TODO: use just the menu item service after menu item repo refactor

    # Find the menu containing this item

    restaurant_menus = menu_service.list_restaurant_menus(cart.restaurant_id)
    target_menu = None
    for m in restaurant_menus:
        if menu_item_id in m.items:
            target_menu = m
            break

    if not target_menu:
        raise MissingValueException("Menu item not found in this restaurant")

    # TODO: Check that the menu item doesn't belong to any other restaurant

    menu_item = menu_item_service.get_menu_item_by_id(target_menu.id, menu_item_id)
    if not menu_item.is_active:
        raise ConstraintViolationException(
            "This item has been discontinued; you can no longer have it in your cart"
        )

    if menu_item_id in cart.items:
        cart.items[menu_item_id].quantity += quantity
    else:
        new_id = ULID()
        cart.items[menu_item_id] = CartItem(
            id=new_id,
            menu_id=target_menu.id,
            menu_item_id=menu_item_id,
            quantity=quantity,
        )

    return carts.update(id=cart.id, items=cart.items, updated_at=_utc_timestamp())


def update_cart_item(user_id: ULID, menu_item_id: ULID, quantity: int) -> Cart:
    """
    Update the quantity of an item in the user's active cart
    """
    cart = get_active_cart(user_id)

    if quantity <= 0:
        if menu_item_id in cart.items:
            del cart.items[menu_item_id]
    else:
        if menu_item_id in cart.items:
            cart.items[menu_item_id].quantity = quantity
        else:
            raise MissingValueException("Item not in the cart")

    return carts.update(id=cart.id, items=cart.items, updated_at=_utc_timestamp())


def clear_cart(user_id: ULID) -> Cart:
    """
    Clear the user's active cart
    """
    cart = get_active_cart(user_id)
    return carts.update(id=cart.id, items={}, updated_at=_utc_timestamp())


def remove_item_from_cart(user_id: ULID, menu_item_id: ULID):
    """
    Remove a particular item from the user's active cart
    """
    cart = get_active_cart(user_id)

    if menu_item_id not in cart.items:
        raise MissingValueException("This item already isn't in the cart")

    del cart.items[menu_item_id]
    return carts.update(id=cart.id, items=cart.items, updated_at=_utc_timestamp())
