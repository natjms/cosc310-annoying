from ulid import ULID

import app.services.delivery as driver_service
import app.services.order as order_service
import app.services.user as user_service
from app.exceptions import ConstraintViolationException
from app.models.order import Order, OrderStatus
from app.models.order_item import OrderItem
from app.services.cart import clear_cart, get_active_cart
from app.services.menu_item import get_menu_item


def init_delivery(order_id: ULID, driver_id: ULID) -> Order:
    order = order_service.get_order_by_id(order_id)
    if order.status != OrderStatus.ready:
        raise ConstraintViolationException("Order isnt ready.")

    driver = driver_service.get_driver(driver_id)
    if driver.is_busy:
        raise ConstraintViolationException("Driver is busy.")

    updated_order = order_service.set_order_status(
        order.id, OrderStatus.out_for_delivery, driver_id=driver_id
    )
    driver_service.update_driver(driver_id, {"is_busy": True})
    return updated_order


def finish_delivery(order_id: ULID) -> Order:
    order = order_service.get_order_by_id(order_id)

    if order.status != OrderStatus.out_for_delivery:
        raise ConstraintViolationException(
            "Order must be out for delivery to be marked as delivered."
        )

    if not order.driver_id:
        raise ConstraintViolationException("Order has no assigned driver.")

    updated_order = order_service.set_order_status(order.id, OrderStatus.delivered)

    driver_service.update_driver(order.driver_id, {"is_busy": False})
    return updated_order


def checkout(user_id: ULID) -> Order:
    """
    Create an order of the active cart

    Constraints:
    - the price of items and the total must be calculated at the moment the
      order is placed (no stashed subtotals)
    - The cart must be cleared after an order is placed
    """

    cart = get_active_cart(user_id)
    user = user_service.find_user_by_id(user_id)
    if len(cart.items) == 0:
        raise ConstraintViolationException("Your cart is empty. Try adding some items")

    order_items = {}
    total = 0.0

    for cart_item in cart.items.values():
        menu_item = get_menu_item(cart_item.menu_item_id)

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

        order_items[order_item.id] = order_item
        total += menu_item.price * cart_item.quantity

    order = order_service.create_order(
        user_id=user_id,
        restaurant_id=cart.restaurant_id,
        items=order_items,
        total_price=total,
        delivery_address=user.delivery_address,
    )

    clear_cart(user_id)

    return order
