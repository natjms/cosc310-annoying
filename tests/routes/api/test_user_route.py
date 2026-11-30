import pytest
from fastapi import status
from fastapi.testclient import TestClient
from ulid import ULID

import app.services.session as session_service
from app import app
from app.exceptions import AuthenticationException

client = TestClient(app)


@pytest.fixture
def test_data(helpers):
    data = helpers.mock_user_and_session("customer")
    yield data
    helpers.wipe_repos("user", "session", "role")


CORRECT_REGISTER_PAYLOAD = {
    "username": "test2",
    "email": "test2@example.com",
    "password_plaintext": "AVeryStr0ngPassw0rd!",
}


def test_register_and_retrieve_success(test_data):
    response = client.post(
        "/api/users/",
        headers={"Content-Type": "application/json"},
        json=CORRECT_REGISTER_PAYLOAD,
    )

    assert response.status_code == status.HTTP_201_CREATED
    assert response.json()["username"] == CORRECT_REGISTER_PAYLOAD["username"]

    user_id = response.json()["id"]

    session = session_service.log_in(
        response.json()["username"], CORRECT_REGISTER_PAYLOAD["password_plaintext"]
    )
    retrieve_response = client.get(
        f"/api/users/{user_id}", headers={"X-Token": session.token}
    )
    assert retrieve_response.status_code == status.HTTP_200_OK
    assert retrieve_response.json()["id"] == user_id


@pytest.mark.parametrize(
    "payload",
    [
        # Missing required data
        {"email": "test2@example.com", "password_plaintext": "AVeryStr0ngPassw0rd!"},
        {"username": "test2", "password_plaintext": "AVeryStr0ngPassw0rd!"},
        {"username": "test2", "email": "test2@example.com"},
        {**CORRECT_REGISTER_PAYLOAD, "username": "This is an invalid username"},
        {**CORRECT_REGISTER_PAYLOAD, "email": "This is an invalid email"},
        {**CORRECT_REGISTER_PAYLOAD, "password_plaintext": "weak"},
    ],
)
def test_validation_errors_in_user_registration(test_data, payload):
    response = client.post(
        "/api/users/", headers={"Content-Type": "application/json"}, json=payload
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_cant_register_duplicate_email(test_data):
    response = client.post(
        "/api/users/",
        headers={"Content-Type": "application/json"},
        json={**CORRECT_REGISTER_PAYLOAD, "email": test_data["user"].email},
    )
    assert response.status_code == status.HTTP_409_CONFLICT


def test_cant_register_duplicate_username(test_data):
    response = client.post(
        "/api/users/",
        headers={"Content-Type": "application/json"},
        json={**CORRECT_REGISTER_PAYLOAD, "username": test_data["user"].username},
    )
    assert response.status_code == status.HTTP_409_CONFLICT


def test_retrieve_user_without_session_fails(test_data):
    response = client.get(f"/api/users/{test_data['user'].id}")
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_retrieve_someone_elses_user_fails(test_data):
    response = client.post(
        "/api/users/",
        headers={"Content-Type": "application/json"},
        json=CORRECT_REGISTER_PAYLOAD,
    )

    response = client.get(
        f"/api/users/{response.json()['id']}",
        headers={"X-Token": test_data["session"].token},
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.parametrize(
    "payload",
    [{"username": "updated_username"}, {"email": "updated_email@example.com"}],
)
def test_update_user_successfully(test_data, payload):
    response = client.patch(
        f"/api/users/{test_data['user'].id}",
        headers={
            "Content-Type": "application/json",
            "X-Token": test_data["session"].token,
        },
        json=payload,
    )

    updated_field = list(payload.keys())[0]

    assert response.status_code == status.HTTP_200_OK
    assert response.json()[updated_field] == payload[updated_field]


@pytest.mark.parametrize(
    "payload",
    [
        {"username": "This is an invalid username"},
        {"email": "This is an invalid email"},
        {"password_plaintext": "weak"},
    ],
)
def test_update_user_with_invalid_payload(test_data, payload):
    response = client.patch(
        f"/api/users/{test_data['user'].id}",
        headers={
            "Content-Type": "application/json",
            "X-Token": test_data["session"].token,
        },
        json=payload,
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_update_password_successfully(test_data):
    response = client.patch(
        f"/api/users/{test_data['user'].id}",
        headers={
            "Content-Type": "application/json",
            "X-Token": test_data["session"].token,
        },
        json={"password_plaintext": "AVeryStr0ngPassw0rd!Updated"},
    )

    assert response.status_code == status.HTTP_200_OK

    with pytest.raises(AuthenticationException):
        session_service.log_in(test_data["user"].username, "AVeryStr0ngPassw0rd!")

    session_service.log_in(test_data["user"].username, "AVeryStr0ngPassw0rd!Updated")


def test_deactivate_account(test_data):
    response = client.delete(
        f"/api/users/{test_data['user'].id}",
        headers={"X-Token": test_data["session"].token},
    )
    assert response.status_code == status.HTTP_204_NO_CONTENT
    with pytest.raises(AuthenticationException):
        session_service.log_in(test_data["user"].username, "AVeryStr0ngPassw0rd!")


def test_deactivate_someone_elses_account_fails(test_data):

    response = client.post(
        "/api/users/",
        headers={"Content-Type": "application/json"},
        json=CORRECT_REGISTER_PAYLOAD,
    )

    response = client.delete(
        f"/api/users/{response.json()['id']}",
        headers={"X-Token": test_data["session"].token},
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN
