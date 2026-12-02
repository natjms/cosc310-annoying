from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException
from ulid import ULID

from app.exceptions import MissingValueException
from app.models.order import Order, OrderStatus, PatchOrderRequest
from app.models.session import Session
from app.models.user import User
from app.services import order as service
from app.services.auth import guard_authorization
from app.services.restaurant import find_restaurant_by_id
from app.services.utils import maybe_ulid

router = APIRouter(prefix="/orders")


def guard_order_access(order, user):
    """
    Raise an exception of the user is not allowed to access this order. A user
    is allowed to access an order under two conditions:
    - It is their own order
    - They own the restaurant at which the order has been placed
    """
    restaurant = find_restaurant_by_id(order.restaurant_id)

    if order.user_id != user.id and restaurant.owner_id != user.id:
        raise HTTPException(
            status_code=403, detail="You do not have access to this order"
        )


@router.get(
    "/",
    summary="Returns the current user's orders",
)
def get_user_orders(
    x_token: Annotated[str, Header()], status: OrderStatus | None = None
) -> list[Order]:
    """
    Return all of the orders created by the active user. If provided, filter
    by the given order status
    """
    (user, *_) = guard_authorization(x_token, {"customer"})

    if status is not None:
        return service.get_user_orders_by_status(user.id, status)
    else:
        return service.get_user_orders(user.id)


@router.get(
    "/restaurants/",
    summary="Get all orders placed to restaurants owned by the user",
)
def get_restaurateur_orders(
    x_token: Annotated[str, Header()], status: OrderStatus | None = None
) -> list[Order]:
    """
    List all orders placed to restaurants owned by the user. If provided, filter
    by the given order status

    The order list is sorted in reverse chronological order
    """
    (user, *_) = guard_authorization(x_token, {"restaurateur"})
    return service.get_restaurateur_orders(user.id, status)


@router.get(
    "/restaurants/{restaurant_id}",
    summary="Returns all orders placed at a given restaurant",
)
def get_restaurant_orders(
    restaurant_id: ULID,
    x_token: Annotated[str, Header()],
    status: OrderStatus | None = None,
) -> list[Order]:
    """
    Returns all orders placed at a given restaurant. If the status parameter
    is given, the orders are filtered by status
    """
    (user, *_) = guard_authorization(x_token, {"restaurateur"})

    restaurant = find_restaurant_by_id(restaurant_id)
    if user.id != restaurant.owner_id:
        raise HTTPException(
            status_code=403, detail="You do not have access to this restaurant's orders"
        )

    return service.get_restaurant_orders(restaurant_id, status)


@router.get(
    "/{order_id}",
    summary="Returns a single order by id for the current user",
    response_model=Order,
)
def get_order_by_id(order_id: ULID, x_token: Annotated[str, Header()]):
    """
    Retrieve a single order.

    A user can access a specific order under two conditions:
    - They are the user that created the order
    - They are the owner of the restaurant where the order was placed
    """
    (user, *_) = guard_authorization(x_token, {"customer", "restaurateur"})

    try:
        order = service.get_order_by_id(order_id)
        guard_order_access(order, user)

        return order
    except MissingValueException as e:
        raise HTTPException(status_code=404, detail=e.message)


@router.get(
    "/{order_id}/status",
    summary="Get the status of a particular order",
)
def get_order_status(
    payload: PatchOrderRequest, order_id: ULID, x_token: Annotated[str, Header()]
) -> dict[str, OrderStatus]:
    """
    Return the status of a particular order

    A user is allowed to access an order under two conditions:
    - It is their own order
    - They own the restaurant at which the order has been placed
    """
    (user, *_) = guard_authorization(x_token, {"customer", "restaurateur"})

    try:
        order = service.get_order_by_id(order_id)
        guard_order_access(order, user)

        return {"status": order.status}
    except MissingValueException as e:
        raise HTTPException(status_code=404, detail=e.message)


@router.patch(
    "/{order_id}/status",
    summary="Update the status of an order",
)
def change_order_status(
    payload: PatchOrderRequest, order_id: ULID, x_token: Annotated[str, Header()]
) -> Order:
    """
    Update the status of the order to the given order status. Only
    restaurateurs are permitted access to this route, and they can only update
    the status of orders placed to their own restaurants
    """
    (user, *_) = guard_authorization(x_token, {"restaurateur"})

    try:
        order = service.get_order_by_id(order_id)
        restaurant = find_restaurant_by_id(order.restaurant_id)

        if restaurant.owner_id != user.id:
            raise HTTPException(
                status_code=403, detail="You do not have access to this order"
            )

        return service.set_order_status(order.id, payload.status)
    except MissingValueException as e:
        raise HTTPException(status_code=404, detail=e.message)


@router.post(
    "/{order_id}/cancel",
    summary="Cancel a specific order",
)
def cancel_order(order_id: ULID, x_token: Annotated[str, Header()]) -> Order:
    """
    Update the status of the order to the given order status. Only
    restaurateurs are permitted access to this route, and they can only update
    the status of orders placed to their own restaurants
    """
    (user, *_) = guard_authorization(x_token, {"customer", "restaurateur"})

    try:
        order = service.get_order_by_id(order_id)
        guard_order_access(order, user)

        return service.cancel_order(order.id)
    except MissingValueException as e:
        raise HTTPException(status_code=404, detail=e.message)
