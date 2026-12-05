from typing import Annotated

from fastapi import APIRouter, Header, HTTPException, Request, Response, status
from ulid import ULID

from app.exceptions import MissingValueException, ResourceConflictException
from app.models.address import Address
from app.models.role import RoleName
from app.models.user import PatchUserRequest, PostUserRequest, User, UserResponse
from app.services.auth import guard_authentication, guard_authorization
from app.services.user import (
    deactivate_user,
    find_user_by_id,
    register_user,
    update_user,
)

router = APIRouter(prefix="/users")


@router.get(
    "/{user_id}",
    summary="Returns a user by ID",
)
def get_user_by_id(user_id: ULID, x_token: Annotated[str, Header()]) -> UserResponse:
    """
    Retrieve a specific user by ID.

    Args:
        user_id: The ID of the user.

    Returns:
        A single user.
    """
    (user, _) = guard_authentication(x_token)
    if user.id != user_id:
        guard_authorization(x_token, {"admin"})
    return UserResponse(**find_user_by_id(user_id).model_dump())


@router.post("/", summary="Register a user")
def create_user(
    payload: PostUserRequest, response: Response, role: RoleName | None = None
) -> UserResponse:
    delivery_address = payload.delivery_address

    data = payload.model_dump()
    del data["delivery_address"]

    new_user = register_user(
        **data,
        delivery_address=delivery_address,
        role=role
    )
    response.status_code = status.HTTP_201_CREATED
    return UserResponse(**new_user.model_dump())


@router.patch("/{user_id}", summary="Update a user")
def patch_user(
    payload: PatchUserRequest,
    user_id: ULID,
    response: Response,
    x_token: Annotated[str, Header()],
) -> UserResponse:
    (user, _) = guard_authentication(x_token)
    if user.id != user_id:
        guard_authorization(x_token, {"admin"})
    updated_user = update_user(user_id, change_set=payload.model_dump())
    response.status_code = status.HTTP_200_OK
    return UserResponse(**updated_user.model_dump())


@router.delete(
    "/{user_id}",
    summary="Deactivate a user, such that you can no longer log in as them",
)
def deactivate_user_request(
    user_id: ULID, response: Response, x_token: Annotated[str, Header()]
) -> None:
    (user, _) = guard_authentication(x_token)
    if user.id != user_id:
        guard_authorization(x_token, {"admin"})
    deactivate_user(user_id)
    response.status_code = status.HTTP_204_NO_CONTENT
