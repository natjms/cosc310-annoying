from typing import Annotated
from ulid import ULID

from fastapi import APIRouter, Header, HTTPException, Response, status
from pydantic import BaseModel

from app.exceptions import MissingValueException
from app.models.menu import Menu, PostMenuRequest
from app.models.restaurant import (
    PatchRestaurantRequest,
    PostRestaurantRequest,
    Restaurant,
)
from app.models.user import User
from app.repositories.repo import UniqueError
from app.services.auth import guard_authorization
from app.services.menu import create_menu, list_restaurant_menus
from app.services.restaurant import (
    create_restaurant,
    find_restaurant_by_id,
    list_all_restaurants,
    update_restaurant,
)
from app.services.restaurant import (
    delete_restaurant as delete_restaurant_service,
    guard_restaurant_ownership
)
from app.services.restaurant import (
    search_restaurants as search_restaurants_service,
)
from app.services.user import find_user_by_id

router = APIRouter(prefix="/restaurants")


@router.get(
    "/",
    summary="Returns a list of all restaurants",
)
def get_all_restaurants() -> list[Restaurant]:
    """
    Retrieve all restaurants.

    Returns:
        A list of all restaurants.
    """
    return list_all_restaurants()


@router.get(
    "/search",
    summary="Search restaurants by name",
)
def search_restaurants(query: str) -> list[Restaurant]:
    """
    Filter for restaurants by name.

    Args:
        query: The name of the restaurant you are looking for.

    Returns:
        A list of matching restaurants.
    """
    return search_restaurants_service(query)


@router.get(
    "/{restaurant_id}",
    summary="Returns the restaurant with the given ID",
)
def get_restaurant_by_id(restaurant_id: str) -> Restaurant:
    """
    Retrieve a restaurant by ID.

    Args:
        restaurant_id: The ID of the restaurant.

    Returns:
        A single restaurant.
    """
    try:
        return find_restaurant_by_id(restaurant_id)
    except MissingValueException as e:
        raise HTTPException(status_code=404, detail=e.message)


@router.patch(
    "/{restaurant_id}",
    summary="Updates a restaurant",
)
def patch_restaurant(
    restaurant_id: ULID,
    request: PatchRestaurantRequest,
    x_token: Annotated[str, Header()],
) -> Restaurant:
    (user, *_) = guard_authorization(x_token, {"restaurateur"})
    guard_restaurant_ownership(restaurant_id, user.id)

    try:
        return update_restaurant(restaurant_id, request.model_dump())
    except UniqueError:
        raise HTTPException(status_code=404, detail="Restaurant does not exist")
    except MissingValueException as e:
        raise HTTPException(status_code=404, detail=e.message)


@router.post(
    "/",
    summary="Creates a new restaurant",
)
def post_restaurant(
    request: PostRestaurantRequest,
    response: Response,
    x_token: Annotated[str, Header()],
) -> Restaurant:
    """
    Post a restaurant.

    Args:
        request: The restaurant data needed for the post request.

    Returns:
        The created restaurant.
    """
    guard_authorization(x_token, {"restaurateur"})
    try:
        new_restaurant = create_restaurant(
            request.owner_id, request.name, request.address
        )
        response.status_code = status.HTTP_201_CREATED
        return new_restaurant
    except MissingValueException as e:
        raise HTTPException(status_code=404, detail=e.message)


@router.delete(
    "/{restaurant_id}",
    summary="Delets a restaurant",
)
def delete_restaurant(
    restaurant_id: str,
    x_token: Annotated[str, Header()],
) -> None:
    (user, *_) = guard_authorization(x_token, {"restaurateur"})
    guard_restaurant_ownership(restaurant_id, user.id)

    try:
        delete_restaurant_service(restaurant_id)
    except MissingValueException:
        raise HTTPException(status_code=404, detail="restaurant does not exist")
