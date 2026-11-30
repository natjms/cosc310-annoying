import contextlib
import datetime  # nts: import UTC
import secrets

from ulid import ULID

from app.exceptions import AuthenticationException, MissingValueException
from app.models import Session
from app.repositories import sessions
from app.repositories.repo import UniqueError
from app.services import user as user_service

SESSION_DURATION = datetime.timedelta(hours=1)
# nts: this means token_hex with this constant is
# going to be 256 characters
SESSION_TOKEN_BYTES = 128


# nts: is this function necessary? it's not even used
def _current_timestamp_utc() -> int:
    return (datetime.utcnow() - datetime(1970, 1, 1)).total_seconds()


def find_session(session_token: str) -> Session:
    try:
        return sessions.unique(token=session_token)
    except UniqueError:
        raise MissingValueException(
            "The given session does not exist. Please try logging in again"
        )


# nts: nothing sweeps the sessions (sessions.json gets super large with time)
# also, 'please verify your credentials' gives away the information that
# an account *does* infact exist, and should be consistent with the exception for
# the user not existing entirely.
def log_in(credential: str, password_plaintext: str) -> Session:
    # nts: duplicate check (ln:46)
    try:
        user = user_service.find_user_by_credential(credential)
    except MissingValueException:
        raise AuthenticationException("unknown user")

    if not user.is_active:
        raise AuthenticationException("cannot log into a deactivated account")

    # duplicate check (ln:37)
    # this already calls find_user_by_credential
    if user_service.validate_credentials(credential, password_plaintext):
        session_token = secrets.token_hex(SESSION_TOKEN_BYTES)
        sessions.create(
            user_id=user.id,
            token=session_token,
            expiry_timestamp_utc=int(
                (datetime.datetime.now(datetime.UTC) + SESSION_DURATION).timestamp()
            ),
        )

        return sessions.unique(token=session_token)
    else:
        raise AuthenticationException("please verify your credentials and try again")


# nts: documentation required.
# also should handle the case of the
# session being already expired.
def log_out(session_token: str) -> None:
    session = find_session(session_token)
    sessions.delete(id=session.id)


def session_is_valid(session_token: str) -> bool:
    """
    Determine if a session is valid. A session is valid if:
    - It exists
    - It hasn't expired
    - It is owned by a user who isn't deactivated
    """
    session = None
    with contextlib.suppress(MissingValueException):
        session = find_session(session_token)

    if session is None:
        return False

    # nts: this also needs to suppress MissingValueException
    user = user_service.find_user_by_id(session.user_id)
    if not user.is_active:
        return False

    current_timestamp_utc = int(datetime.datetime.now(datetime.UTC).timestamp())
    return session.expiry_timestamp_utc > current_timestamp_utc
