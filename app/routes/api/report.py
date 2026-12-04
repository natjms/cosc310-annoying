from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException
from ulid import ULID

from app.models.role import RoleName
from app.services.auth import guard_authorization
from app.services.report import (
    BaseReport,
    CompositeReport,
    RestaurantReport,
    create_composite_report,
    create_restaurant_report,
)
from app.services.restaurant import find_restaurant_by_id, find_restaurants_by_owner

router = APIRouter(prefix="/reports")


@router.get(
    "/all",
    summary="Returns the composite report of all restaurants owned by the current user",
)
def get_reports_all(x_token: Annotated[str, Header()]) -> CompositeReport:
    (user, _, _) = guard_authorization(x_token, {RoleName.restaurateur})
    return create_composite_report(
        [restaurant.id for restaurant in find_restaurants_by_owner(user.id)]
    )


@router.get(
    "/{restaurant_id}",
    summary="Returns the report for a specific restaurant owned by the current user",
)
def get_report_restaurant(
    restaurant_id: ULID, x_token: Annotated[str, Header()]
) -> RestaurantReport:
    (user, _, _) = guard_authorization(x_token, {RoleName.restaurateur})

    restaurant = find_restaurant_by_id(restaurant_id)
    if user.id != restaurant.owner_id:
        raise HTTPException(
            status_code=403, detail="You do not have access to this restaurant's orders"
        )

    return create_restaurant_report(restaurant.id)
