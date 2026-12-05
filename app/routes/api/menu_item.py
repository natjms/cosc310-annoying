from typing import Annotated

from fastapi import APIRouter, Header, HTTPException, Response, status
from pydantic import AfterValidator, BaseModel
from ulid import ULID

import app.validators as v
from app.exceptions import MissingValueException, ResourceConflictException
from app.models import MenuItem
from app.models.menu_item import PatchMenuItemRequest, PostMenuItemRequest
from app.services import menu as menu_service
from app.services import menu_item as menu_item_service
from app.services.auth import guard_authorization
from app.services.restaurant import guard_restaurant_ownership

router = APIRouter(prefix="/menu-items")


@router.get(
    "/",
    summary="Get all menu items by menu ID.",
)
def get_all_menu_items(menu: str, include_inactive: bool = False) -> list[MenuItem]:
    """
    Retrieve all menu items from a given restaurant menu.

    Args:
        menu: The ID of the menu.

    Returns:
        A list of menu items.
    """
    try:
        menu_service.get_menu_by_id(menu)
    except MissingValueException as e:
        raise HTTPException(status_code=404, detail=e.message)
    return menu_item_service.list_menu_items(menu, include_inactive=include_inactive)


@router.get(
    "/{menu_item_id}",
    summary="Get a menu item by menu ID and menu item ID.",
)
def get_menu_item_by_id(
    menu_item_id: str,
) -> MenuItem:
    """
    Retrieve a specific menu item by ID.

    Args:
        menu: The ID of the menu.
        menu_item_id: The ID of the menu item.

    Returns:
        A single menu item.
    """
    try:
        return menu_item_service.get_menu_item(
            menu_item_id,
        )
    except MissingValueException as e:
        raise HTTPException(status_code=404, detail=e.message)


@router.patch(
    "/{menu_item_id}",
    summary="Update a menu item by menu ID and menu item ID.",
)
def patch_menu_item(
    menu_item_id: str,
    request: PatchMenuItemRequest,
    x_token: Annotated[str, Header()],
) -> MenuItem:
    """
    Update an existing menu ID

    Path arguments:
        menu_item_id: The ID of the menu item.

    Body arguments:
        name: New name for the menu item. Optional
        price: New cost of the menu item. Optional

    Returns:
        A single menu item.
    """
    (user, *_) = guard_authorization(x_token, {"restaurateur"})

    try:
        menu_item = menu_item_service.get_menu_item(menu_item_id)
        guard_restaurant_ownership(menu_item.restaurant_id, user.id)

        return menu_item_service.update_menu_item(menu_item_id, request.model_dump())
    except ResourceConflictException as e:
        raise HTTPException(status_code=409, detail=e.message)
    except MissingValueException as e:
        raise HTTPException(status_code=404, detail=e.message)


@router.post(
    "/",
    summary="Create a new menu item given the menu ID",
)
def post_menu_item(
    menu: str,
    request: PostMenuItemRequest,
    response: Response,
    x_token: Annotated[str, Header()],
) -> MenuItem:
    """
    Create a new menu item

    Args:
        menu: The ID of the menu.

    Body arguments:
        name: New name for the menu item. Optional
        price: New cost of the menu item. Optional

    Returns:
        A single menu item.
    """
    (user, *_) = guard_authorization(x_token, {"restaurateur"})
    try:
        menu_data = menu_service.get_menu_by_id(menu)
        guard_restaurant_ownership(menu_data.restaurant_id, user.id)

        new_menu_item = menu_item_service.create_menu_item(
            menu, request.name, request.price
        )
        response.status_code = status.HTTP_201_CREATED
        return new_menu_item
    except MissingValueException as e:
        raise HTTPException(status_code=404, detail=e.message)


@router.post(
    "/{menu_item_id}/deactivate", summary="Deactivate a menu item using the id"
)
def deactivate_menu_item(
    menu_item_id: str,
    response: Response,
    x_token: Annotated[str, Header()],
) -> None:
    (user, *_) = guard_authorization(x_token, {"restaurateur"})
    try:
        menu_item = menu_item_service.get_menu_item(menu_item_id)
        guard_restaurant_ownership(menu_item.restaurant_id, user.id)
        menu_item_service.deactivate_menu_item(menu_item_id)
        response.status_code = status.HTTP_204_NO_CONTENT
    except MissingValueException as e:
        raise HTTPException(status_code=404, detail=e.message)


@router.post("/{menu_item_id}/activate", summary="Activate a menu item using the id")
def activate_menu_item(
    menu_item_id: str,
    response: Response,
    x_token: Annotated[str, Header()],
) -> None:
    (user, *_) = guard_authorization(x_token, {"restaurateur"})
    try:
        menu_item = menu_item_service.get_menu_item(menu_item_id)
        guard_restaurant_ownership(menu_item.restaurant_id, user.id)
        menu_item_service.activate_menu_item(menu_item_id)
        response.status_code = status.HTTP_204_NO_CONTENT
    except MissingValueException as e:
        raise HTTPException(status_code=404, detail=e.message)
