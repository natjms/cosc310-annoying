import pytest
from fastapi.testclient import TestClient
from ulid import ULID

from app import app

client = TestClient(app)


def test_create_and_retrieve_menu(full_restaurant):

    response = client.post(
        f"/api/menus/",
        headers={
            "Content-Type": "application/json",
            "X-Token": full_restaurant["session"].token,
        },
        json={
            "restaurant_id": str(full_restaurant["restaurant"].id),
            "name": "Test Menu",
        },
    )

    assert response.status_code == 201

    created_menu = response.json()
    response = client.get(f"/api/menus/{created_menu['id']}")
