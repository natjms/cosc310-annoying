from typing import Annotated

from fastapi import APIRouter, Header, Response, status
from ulid import ULID

from app.exceptions import AuthenticationException, MissingValueException
from app.models.session import PostSessionRequest, SessionResponse
from app.models.user import UserResponse
from app.services.auth import guard_authentication, log_in, log_out
from app.services.role import find_user_roles
from app.services.user import find_user_by_id

router = APIRouter(prefix="/auth")


@router.post("/login", summary="Log in, creating a session token")
def post_login(payload: PostSessionRequest, response: Response) -> SessionResponse:
    session = log_in(payload.username_or_email, payload.password_plaintext)
    response.status_code = status.HTTP_200_OK
    return SessionResponse(
        **session.model_dump(),
        user=UserResponse(**find_user_by_id(session.user_id).model_dump()),
        roles=find_user_roles(session.user_id),
    )


@router.post("/logout", summary="Log out, removing the session")
def post_logout(response: Response, x_token: Annotated[str, Header()]) -> None:
    (_, session) = guard_authentication(x_token)
    log_out(session.token)
