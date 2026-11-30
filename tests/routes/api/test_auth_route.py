import pytest
from fastapi import status
from fastapi.testclient import TestClient
from ulid import ULID

from app import app
from app.exceptions import AuthenticationException
from app.services import session as session_service

client = TestClient(app)


def test_login_successful(user):
    response = client.post(
        "/api/auth/login",
        headers={"Content-Type": "application/json"},
        json={
            "username_or_email": user.username,
            "password_plaintext": "AVeryStr0ngPassw0rd!",
        },
    )

    assert response.status_code == status.HTTP_200_OK
    assert "token" in response.json()


def test_login_fails_with_incorrect_credentials(user):
    response = client.post(
        "/api/auth/login",
        headers={"Content-Type": "application/json"},
        json={
            "username_or_email": user.email,
            "password_plaintext": "incorrect password",
        },
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_login_fails_with_insufficient_credentials():
    response = client.post(
        "/api/auth/login",
        headers={"Content-Type": "application/json"},
        json={"username_or_email": "test"},
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_logout_successfully(user):
    response = client.post(
        "/api/auth/login",
        headers={"Content-Type": "application/json"},
        json={
            "username_or_email": user.username,
            "password_plaintext": "AVeryStr0ngPassw0rd!",
        },
    )

    session = response.json()

    response = client.post("/api/auth/logout", headers={"X-Token": session["token"]})

    assert response.status_code == status.HTTP_200_OK
    assert not session_service.session_is_valid(session["token"])


def test_cannot_logout_with_non_existant_session():
    response = client.post("/api/auth/logout", headers={"X-Token": "faketoken"})

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
