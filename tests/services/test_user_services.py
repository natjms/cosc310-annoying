import pytest

from app.exceptions import MissingValueException, ResourceConflictException
from app.services import user as user_service

def test_register_and_retrieve_user(user):
    new_user = user_service.register_user(
        username="test2", email="test2@example.com", password_plaintext="password"
    )
    assert user_service.find_user_by_username("test2").id == new_user.id
    assert user_service.find_user_by_email("test2@example.com").id == new_user.id
    assert user_service.find_user_by_id(new_user.id).username == new_user.username


def test_attempt_to_register_duplicate_username_raises(user):
    with pytest.raises(ResourceConflictException):
        user = user_service.register_user(
            username=user.username, email=user.email, password_plaintext="password"
        )


def test_validate_credentials_with_invalid_account_raises():
    with pytest.raises(MissingValueException):
        user_service.validate_credentials("non_existant_account", "password")


def test_validate_credentials_with_incorrect_password_fails(user):
    assert (
        not user_service.validate_credentials(user.username, "incorrect_password")
    )


def test_validate_credentials_with_password_succeeds(user):
    assert user_service.validate_credentials(user.username, "AVeryStr0ngPassw0rd!")
