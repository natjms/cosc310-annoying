from typing import Annotated

from fastapi import APIRouter, Header, HTTPException, Response, status
from pydantic import AfterValidator, BaseModel
from ulid import ULID

import app.validators as v
from app.exceptions import ConstraintViolationException, MissingValueException
from app.models.favourite import Favourite
from app.models.user import User
from app.repositories import utils
from app.services import favourites as favourites_service
from app.services.auth import guard_authorization
from app.services.utils import maybe_ulid

router = APIRouter(prefix="/favourite")


@router.get(
    "/",
    summary="returns favourites for current user",
)
def get_favourite(x_token: Annotated[str, Header()]) -> list[Favourite]:
    (user, *_) = guard_authorization(x_token, {"customer"})
    return favourites_service.list_user_favourites(user.id)


@router.delete(
    "/{restaurant_id}",
    summary="deletes the users favourites for the current restaurant",
)
def remove_favourite(restaurant_id: ULID, x_token: Annotated[str, Header()]):
    (user, *_) = guard_authorization(x_token, {"customer"})
    try:
        favourites_service.remove_favourite(user.id, restaurant_id)
        return {"message": "removed favourite."}
    except MissingValueException as e:
        raise HTTPException(status_code=404, detail=e.message)


@router.post(
    "/",
    summary="add favourites to a users account",
)
def add_favourite(restaurant_id: ULID, x_token: Annotated[str, Header()]) -> Favourite:
    (user, *_) = guard_authorization(x_token, {"customer"})
    return favourites_service.add_favourite(user.id, restaurant_id)
