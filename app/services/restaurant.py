from fastapi import HTTPException, status
from ulid import ULID

from app.exceptions import AuthenticationException, MissingValueException
from app.models.restaurant import Restaurant
from app.models.role import RoleName
from app.repositories.repo import UniqueError
from app.repositories.restaurant import restaurants
from app.services.role import user_has_role
from app.services.user import find_user_by_id


def list_all_restaurants(include_inactive: bool = False) -> list[Restaurant]:
    if include_inactive:
        return restaurants.select()
    else:
        return restaurants.select(is_active=True)


def find_restaurant_by_id(restaurant_id: ULID | str) -> Restaurant:
    try:
        return restaurants.unique(id=restaurant_id)
    except UniqueError:
        raise MissingValueException("The given restaurant does not exist")


def find_restaurants_by_owner(user_id: ULID) -> list[Restaurant]:
    return restaurants.select(owner_id=user_id)


def create_restaurant(
    owner_id: ULID,
    name: str,
    address: str,
) -> Restaurant:
    _ = find_user_by_id(owner_id)
    return restaurants.create(owner_id=owner_id, name=name, address=address)


def search_restaurants(query: str) -> list[Restaurant]:
    all_restaurants = list_all_restaurants()
    query_lower = query.lower()
    return [r for r in all_restaurants if query_lower in r.name.lower()]


def update_restaurant(restaurant_id: str, data: dict) -> Restaurant:
    data = {k: v for k, v in data.items() if v is not None}

    if "owner_id" in data:
        _ = find_user_by_id(data["owner_id"])

    return restaurants.update(id=restaurant_id, **data)


def set_restaurant_active(restaurant_id: ULID, is_active: bool) -> Restaurant:
    restaurant = find_restaurant_by_id(restaurant_id)
    if is_active == restaurant.is_active:
        return restaurant
    return restaurants.update(id=restaurant_id, is_active=is_active)


def deactivate_restaurant(restaurant_id: ULID) -> Restaurant:
    return set_restaurant_active(restaurant_id, False)


def guard_restaurant_ownership(restaurant_id: ULID, user_id: ULID) -> None:
    try:
        restaurant = find_restaurant_by_id(restaurant_id)
    except MissingValueException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)

    if user_has_role(user_id, RoleName.admin):
        return

    if restaurant.owner_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot manage this restaurant",
        )
