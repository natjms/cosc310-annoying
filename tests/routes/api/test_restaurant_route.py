import pytest
from fastapi.testclient import TestClient
from ulid import ULID

from app import app
from app.exceptions import MissingValueException

client = TestClient(app)


def test_cannot_get_nonexistant_restaurant():
    response = client.get(f"/api/restaurants/{ULID()}")
    assert response.status_code == 404


def test_create_and_retrieve_restaurant(full_restaurant):
    create_response = client.post(
        "/api/restaurants/",
        headers={
            "Content-Type": "application/json",
            "X-Token": full_restaurant["session"].token,
        },
        json={
            "owner_id": str(full_restaurant["user"].id),
            "name": "Created Restaurant",
            "address": "123 Address Street",
        },
    )

    assert create_response.status_code == 201
    new_restaurant_id = create_response.json()["id"]

    retrieve_response = client.get(f"/api/restaurants/{new_restaurant_id}")
    assert retrieve_response.json()["name"] == "Created Restaurant"


def test_attempt_to_create_restaurant_with_fake_user(full_restaurant):
    create_response = client.post(
        "/api/restaurants/",
        headers={
            "Content-Type": "application/json",
            "X-Token": full_restaurant["session"].token,
        },
        json={
            "owner_id": str(ULID()),
            "name": "Created Restaurant",
            "address": "123 Address Street",
        },
    )

    assert create_response.status_code == 404


def test_update_restaurant(full_restaurant):
    update_response = client.patch(
        f"/api/restaurants/{full_restaurant['restaurant'].id}",
        headers={
            "Content-Type": "application/json",
            "X-Token": full_restaurant["session"].token,
        },
        json={"name": "Updated Restaurant"},
    )

    assert update_response.status_code == 200

    retrieve_response = client.get(
        f"/api/restaurants/{full_restaurant['restaurant'].id}"
    )
    assert retrieve_response.json()["name"] == "Updated Restaurant"
