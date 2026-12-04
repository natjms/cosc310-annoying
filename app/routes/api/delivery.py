from typing import Annotated

from fastapi import APIRouter, Header, HTTPException

from app.exceptions import MissingValueException
from app.models.delivery import Driver
from app.services import delivery as delivery_service
from app.services.auth import guard_authorization

router = APIRouter(prefix="/delivery")


@router.post("/", summary="add a new driver")
def create_driver(name: str, x_token: Annotated[str, Header()] = None) -> Driver:
    guard_authorization(x_token, {"admin"})
    return delivery_service.create_driver(name)


# business/whatever decision?
@router.get("/", summary="list drivers (customers can not do this)")
def list_drivers(
    x_token: Annotated[str, Header()], include_inactive: bool = False
) -> list[Driver]:
    guard_authorization(x_token, {"admin"})
    return delivery_service.list_drivers(include_inactive)


@router.get("/{driver_id}", summary="get driver by ID")
def get_driver(driver_id: str, x_token: Annotated[str, Header()]) -> Driver:
    guard_authorization(x_token, {"customer", "restaurateur", "admin"})
    try:
        return delivery_service.get_driver(driver_id)
    except MissingValueException as e:
        raise HTTPException(status_code=404, detail=e.message)
