from datetime import UTC, datetime

from ulid import ULID

from app.exceptions import ConstraintViolationException, MissingValueException
from app.models.address import Address
from app.models.order import (
    ORDER_STATE_TRANSITIONS,
    Order,
    OrderStatus,
    OrderStatusChanges,
)
from app.models.order_item import OrderItem
from app.repositories.order import orders
from app.repositories.repo import UniqueError
from app.services.restaurant import find_restaurants_by_owner

from .utils import utc_timestamp_now


def create_order(
    user_id: ULID,
    restaurant_id: ULID,
    items: dict[ULID, OrderItem],
    total_price: float,
    delivery_address: Address | None = None,
) -> Order:
    """
    Create an order. Note that this function does not represent a complete
    "checkout"; it merely creates an order object. Checkout must be conducted
    with the app.services.checkout service
    """
    return orders.create(
        user_id=user_id,
        restaurant_id=restaurant_id,
        items=items,
        total_price=total_price,
        updated_at=utc_timestamp_now(),
        status=OrderStatus.placed,
    )


def get_user_orders(user_id: ULID, status: OrderStatus | None = None) -> list[Order]:
    query = {"user_id": user_id, "_order_by": "updated_at", "_order_desc": True}

    if status is not None:
        query["status"] = status

    return orders.select(**query)


def get_restaurant_orders(
    restaurant_id: ULID, status: OrderStatus | None = None
) -> list[Order]:
    query = {
        "restaurant_id": restaurant_id,
        "_order_by": "updated_at",
        "_order_desc": True,
    }

    if status is not None:
        query["status"] = status

    return orders.select(**query)


def get_restaurateur_orders(user_id: ULID, status: OrderStatus | None = None):
    """
    Return all orders placed to a restaurant owned by the given user. Orders
    are returned in reverse chronological order by when they were last updated
    """
    restaurants = find_restaurants_by_owner(user_id)
    # name uses snarfed so it doesn't shadow the repo
    snarfed_orders = []

    for restaurant in restaurants:
        restaurant_orders = get_restaurant_orders(restaurant.id, status)
        snarfed_orders.extend(restaurant_orders)

    return sorted(snarfed_orders, key=lambda o: o.updated_at, reverse=True)


def get_order_by_id(order_id: ULID) -> Order:
    try:
        return orders.unique(id=order_id)
    except UniqueError:
        raise MissingValueException("Order not found")


def set_order_status(
    order_id: ULID, status: OrderStatus, driver_id: ULID | None = None
) -> Order:
    order = get_order_by_id(order_id)

    if status == order.status and (driver_id is None or driver_id == order.driver_id):
        return orders.update(id=order_id, status=status)

    if status not in ORDER_STATE_TRANSITIONS[order.status]:
        raise ConstraintViolationException(
            "It is not possible to change " + f"{order.status} to {status}"
        )

    time_now = datetime.now(UTC)

    update_order = {
        "id": order.id,
        "status": status,
        "updated_at": time_now,
        "status_history": [
            *order.status_history,
            OrderStatusChanges(status=status, changed_at=time_now),
        ],
    }

    if driver_id is not None:
        update_order["driver_id"] = driver_id

    return orders.update(**update_order)


def cancel_order(order_id: ULID) -> Order:
    return set_order_status(order_id, OrderStatus.cancelled)
