from typing import Annotated

from fastapi import APIRouter, Header, HTTPException, Response, status
from pydantic import AfterValidator, BaseModel
from ulid import ULID

import app.validators as v
from app.auth import guard_authorization
from app.exceptions import ConstraintViolationException, MissingValueException
from app.models.cart import Cart
from app.models.cart_item import (
    CartItemResponse,
    PatchCartItemRequest,
    PostCartItemRequest,
)
from app.models.session import Session
from app.models.user import User
from app.repositories import utils
from app.services import cart as service
from app.services.utils import maybe_ulid

router = APIRouter(prefix="/carts")


@router.get(
    "/",
    summary="Returns the current active cart for the curent user",
)
def get_active_cart(x_token: Annotated[str, Header()]) -> Cart:
    """
    Get the active cart for the user making the request

    Returns a Cart including all cart items

    Returns 404 if the user does not currently have an active cart. In this
    case, they should make an empty POST request to
    `/api/carts/activate?restaurant_id={id}`
    """
    (user, *_) = guard_authorization(x_token, {"customer"})

    try:
        return service.get_active_cart(user.id)
    except MissingValueException as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete(
    "/",
    summary="Clears the current active cart for the current restaurant",
)
def clear_active_cart(x_token: Annotated[str, Header()], response: Response):
    """
    Remove all items from the active cart.

    Returns 404 if the user does not currently have an active cart.
    """
    (user, *_) = guard_authorization(x_token, {"customer"})

    try:
        active_cart = service.get_active_cart(user.id)
        service.clear_cart(user.id, active_cart.restaurant_id)
        response.status_code = status.HTTP_204_NO_CONTENT
    except MissingValueException as e:
        raise HTTPException(status_code=404, detail=e.message)


@router.post(
    "/activate",
    summary="Returns the cart items for the given restaurant",
)
def activate_cart(restaurant_id: ULID, x_token: Annotated[str, Header()]) -> Cart:
    """
    Sets the active cart, deactivating the previous active cart if there was
    one.

    Query parameters:
    - `restaurant_id` - the ID of the restaurant to activate

    Returns the cart for the given restaurant, now the active cart
    """
    (user, *_) = guard_authorization(x_token, {"customer"})

    try:
        return service.activate_cart(user.id, maybe_ulid(restaurant_id))
    except MissingValueException as e:
        raise HTTPException(status_code=404, detail=e.message)


@router.post(
    "/add",
    summary="Updates the cart items for the given restaurant",
)
def add_item_to_cart(
    payload: PostCartItemRequest, response: Response, x_token: Annotated[str, Header()]
) -> CartItemResponse:
    """
    Add an item to the cart.

    When successful, returns the created cart item

    Returns 400 if the item belongs to another restaurant or isn't active.
    Returns 404 if the item does not exist.
    """
    (user, *_) = guard_authorization(x_token, {"customer"})

    try:
        cart = service.add_item_to_cart(user.id, payload.menu_item_id, payload.quantity)
        response.status_code = status.HTTP_201_CREATED
        return cart.items[payload.menu_item_id]

    except MissingValueException as e:
        raise HTTPException(status_code=404, detail=e.message)
    except ConstraintViolationException as e:
        raise HTTPException(status_code=400, detail=e.message)


@router.patch(
    "/{menu_item_id}",
    summary="Update the quantity of a menu item in the cart",
)
def update_cart_item(
    menu_item_id: ULID, payload: PatchCartItemRequest, x_token: Annotated[str, Header()]
) -> Cart:
    """
    Update a cart item, setting the quantity.

    Path parameters:
    - `menu_item_id` - ID of the menu item in the cart to update

    Returns the updated, active cart

    Returns 404 if no cart is active or if the menu item is not in the active
    cart.
    """
    (user, *_) = guard_authorization(x_token, {"customer"})

    try:
        return service.update_cart_item(user.id, menu_item_id, payload.quantity)
    except MissingValueException as e:
        raise HTTPException(status_code=404, detail=e.message)


@router.delete(
    "/{menu_item_id}",
    summary="Update the quantity of a menu item in the cart",
)
def remove_cart_item(
    menu_item_id: ULID,
    response: Response,
    x_token: Annotated[str, Header()],
):
    """
    Removes an item from the cart

    Path parameters:
    - `menu_item_id` - ID of the menu item in the cart to remove

    Returns 404 if the menu item is not in the cart.
    """
    (user, *_) = guard_authorization(x_token, {"customer"})

    try:
        service.remove_item_from_cart(user.id, menu_item_id)

        response.status_code = status.HTTP_204_NO_CONTENT
    except MissingValueException as e:
        raise HTTPException(status_code=404, detail=e.message)
