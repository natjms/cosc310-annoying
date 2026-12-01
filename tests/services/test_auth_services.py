import pytest

from app.exceptions import AuthenticationException, MissingValueException
from app.services import auth as auth_service
from app.services import session as session_service


def test_log_in_succeeds_with_username(user):
    session = auth_service.log_in(user.username, "AVeryStr0ngPassw0rd!")
    assert session.user_id == user.id


def test_log_in_succeeds_with_email(user):
    session = auth_service.log_in(user.email, "AVeryStr0ngPassw0rd!")
    assert session.user_id == user.id


def test_log_in_with_invalid_account_raises():
    with pytest.raises(AuthenticationException):
        auth_service.log_in("fake_user", "password")


def test_log_in_with_invalid_password_raises(user):
    with pytest.raises(AuthenticationException):
        auth_service.log_in(user.email, "invalid_password")


def test_log_out_succeeds(user):
    session = auth_service.log_in(user.username, "AVeryStr0ngPassw0rd!")
    auth_service.log_out(session.token)

    with pytest.raises(MissingValueException):
        session_service.find_session(session.token)


def test_log_out_fails_for_fake_session():
    with pytest.raises(MissingValueException):
        auth_service.log_out("fakesessiontoken")
