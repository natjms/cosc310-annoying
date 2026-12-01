from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel
from ulid import ULID

from app.exceptions import MissingValueException
from app.models.order import Order
from app.models.session import Session
from app.models.user import User
from app.services import order as service
from app.services.auth import guard_authorization
from app.services.utils import maybe_ulid

router = APIRouter()


@router.get(
    "/orders/",
    summary="Returns the current active orders for the current user",
)
def get_all_orders(x_token: Annotated[str, Header()]) -> list[Order]:
    """
    Retrieve what from who.

    Args:
        arg1: what it does

    Returns:
        what?
    """
    (user, *_) = guard_authorization({"customer"})

    try:
        return service.get_all_orders(user.id)
    except MissingValueException:
        raise HTTPException(status_code=404, detail="missing value")


@router.post(
    "/orders/",
    summary="Creates order for the current user",
    response_model=Order,
)
def create_order(restaurant_id: str, x_token: Annotated[str, Header()]):
    (user, *_) = guard_authorization({"customer"})
    try:
        return service.create_order_from_cart(user.id, maybe_ulid(restaurant_id))
    except MissingValueException:
        raise HTTPException(status_code=400, detail="bad request")


@router.get(
    "/orders/{order_id}",
    summary="Returns a single order by id for the current user",
    response_model=Order,
)
def get_order_by_id(order_id: str, x_token: Annotated[str, Header()]):
    (user, *_) = guard_authorization({"customer"})
    try:
        return service.get_order_by_id(user.id, maybe_ulid(order_id))
    except MissingValueException:
        raise HTTPException(status_code=404, detail="bad request")


# STUB STUB STUB
@router.patch(
    "/orders/{order_id}",
    summary="Updates a single order by id for the current user",
    response_model=Order,
)
def update_order_by_id(order_id: str, x_token: Annotated[str, Header()]):
    (user, *_) = guard_authorization({"customer"})
    try:
        return service.update_order(user.id, maybe_ulid(order_id), status="preparing")
    except MissingValueException:
        raise HTTPException(status_code=404, detail="missing value")


@router.post(
    "/orders/{order_id}/cancel",
    summary="Cancels a single order by id for the current user",
    response_model=Order,
)
def cancel_order_by_id(order_id: str, x_token: Annotated[str, Header()]):
    (user, *_) = guard_authorization({"customer"})
    try:
        return service.cancel_order(user.id, maybe_ulid(order_id))
    except MissingValueException:
        raise HTTPException(status_code=404, detail="missing value")
