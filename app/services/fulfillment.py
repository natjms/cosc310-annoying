from ulid import ULID

from app.exceptions import ConstraintViolationException
from app.models.order import Order, OrderStatus
from app.models.order_item import OrderItem
from app.services.cart import clear_cart, get_active_cart
from app.services.menu_item import get_menu_item_by_id
from app.services.order import create_order


def checkout(user_id: ULID) -> Order:
    """
    Create an order of the active cart

    Constraints:
    - the price of items and the total must be calculated at the moment the
      order is placed (no stashed subtotals)
    - The cart must be cleared after an order is placed
    """

    cart = get_active_cart(user_id)

    if len(cart.items) == 0:
        raise ConstraintViolationException("Your cart is empty. Try adding some items")

    order_items = {}
    total = 0.0

    for cart_item in cart.items.values():
        menu_item = get_menu_item_by_id(cart_item.menu_id, cart_item.menu_item_id)

        if not menu_item.is_active:
            raise ConstraintViolationException(
                f"Item {menu_item.name} is no longer available for purchase"
            )

        order_item = OrderItem(
            id=ULID(),
            menu_id=cart_item.menu_id,
            menu_item_id=cart_item.menu_item_id,
            quantity=cart_item.quantity,
            price_at_order_time=menu_item.price,
            name_at_order_time=menu_item.name,
        )

        order_items[menu_item.id] = order_item
        total += menu_item.price * cart_item.quantity

    order = create_order(
        user_id=user_id,
        restaurant_id=cart.restaurant_id,
        items=order_items,
        total_price=total,
    )

    clear_cart(user_id)

    return order
