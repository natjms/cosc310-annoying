from typing import Annotated

from fastapi import Header, HTTPException

import app.services.role as role_service
import app.services.session as session_service
import app.services.user as user_service
from app.exceptions import AuthenticationException, MissingValueException
from app.models.role import RoleName
from app.models.session import Session
from app.models.user import User


def guard_authentication(x_token: str):
    try:
        session = session_service.find_session(x_token)
    except MissingValueException:
        raise HTTPException(
            status_code=401, detail="Session not found. Please try logging in again"
        )

    if not session_service.session_is_valid(session.token):
        session_service.destroy_session(session.token)
        raise HTTPException(
            status_code=401,
            detail="Your session has expired. Please try logging in again",
        )

    user = user_service.find_user_by_id(session.user_id)

    return (user, session)


def guard_authorization(
    x_token: str, required_roles: set[RoleName]
) -> tuple[User, set[RoleName], Session]:
    """
    Function invoked at the start of a route function to ensure only
    authenticated users with one of a set of roles can access it

    - Raises an HTTPException with status code 403 if the user lacks any of the
      expected roles
    - Raises an HTTPException if the user is unauthenticated (see
      `app.services.session.guard_authentication` for more information)
    """
    (user, session) = guard_authentication(x_token)

    if role_service.user_has_role(user.id, RoleName.admin):
        return (user, required_roles, session)

    if not role_service.user_has_any_roles_of(user.id, required_roles):
        allowed_roles = ", ".join(required_roles)
        raise HTTPException(
            status_code=403,
            detail=f"Only the following kinds of users can do this: {', '.join(required_roles)}",
        )

    return (user, role_service.find_user_roles(user.id), session)


def log_in(credential: str, password_plaintext: str) -> Session:
    try:
        user = user_service.find_user_by_credential(credential)
    except MissingValueException:
        raise AuthenticationException("Unknown user")

    if not user.is_active:
        raise AuthenticationException("Cannot log into a deactivated account")

    if user_service.validate_credentials(credential, password_plaintext):
        return session_service.create_session(user.id)
    else:
        raise AuthenticationException("Please verify your credentials and try again")


def log_out(session_token: str) -> None:
    session_service.destroy_session(session_token)
