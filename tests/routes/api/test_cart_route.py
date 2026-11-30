import pytest
from fastapi import status
from fastapi.testclient import TestClient
from ulid import ULID

from app import app
from app.exceptions import ConstraintViolationException, MissingValueException

client = TestClient(app)


@pytest.fixture
def test_data(helpers):
    full_restaurant1 = helpers.mock_full_restaurant()
    full_restaurant2 = helpers.mock_full_restaurant()
    customer = helpers.mock_user_and_session("customer")

    yield {
        "menu_items1": full_restaurant1["menu_items"],
        "menu_items2": full_restaurant2["menu_items"],
        "restaurant1": full_restaurant1["restaurant"],
        "restaurant2": full_restaurant2["restaurant"],
        "user": customer["user"],
        "session": customer["session"],
    }

    helpers.wipe_repos("user", "role", "session", "restaurant", "menu", "cart", "order")


def test_get_active_cart_with_no_active_cart(test_data):
    response = client.get(
        "/api/carts",
        headers={"X-Token": test_data["session"].token},
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_activate_and_get_cart(test_data):
    response = client.post(
        f"/api/carts/activate?restaurant_id={test_data['restaurant1'].id}",
        headers={"X-Token": test_data["session"].token},
    )

    assert response.status_code == status.HTTP_200_OK

    response = client.get(
        "/api/carts",
        headers={"X-Token": test_data["session"].token},
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["restaurant_id"] == test_data["restaurant1"].id


def test_cannot_activate_restaurant_that_doesnt_exist(test_data):
    response = client.post(
        f"/api/carts/activate?restaurant_id={ULID()}",
        headers={"X-Token": test_data["session"].token},
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_add_item_to_cart(test_data):
    response = client.post(
        f"/api/carts/activate?restaurant_id={test_data['restaurant1'].id}",
        headers={"X-Token": test_data["session"].token},
    )
    assert response.status_code == 200

    response = client.post(
        "/api/carts/add",
        headers={"X-Token": test_data["session"].token},
        json={"menu_item_id": str(test_data["menu_items1"][0].id), "quantity": 2},
    )
    assert response.status_code == 201

    response = client.post(
        "/api/carts/add",
        headers={"X-Token": test_data["session"].token},
        json={"menu_item_id": str(test_data["menu_items1"][1].id), "quantity": 3},
    )

    client.post(
        "/api/carts/add",
        headers={"X-Token": test_data["session"].token},
        json={"menu_item_id": str(test_data["menu_items1"][0].id), "quantity": 4},
    )

    response = client.get(
        "/api/carts/",
        headers={"X-Token": test_data["session"].token},
    )

    cart_items = response.json()["items"]

    assert len(cart_items) == 2
    assert cart_items[str(test_data["menu_items1"][0].id)]["quantity"] == 6
    assert cart_items[str(test_data["menu_items1"][1].id)]["quantity"] == 3


def test_add_cart_item_from_different_restaurant(test_data):
    client.post(
        f"/api/carts/activate?restaurant_id={test_data['restaurant1'].id}",
        headers={"X-Token": test_data["session"].token},
    )

    response = client.post(
        "/api/carts/add",
        headers={"X-Token": test_data["session"].token},
        json={"menu_item_id": str(test_data["menu_items2"][0].id), "quantity": 1},
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_remove_cart_item(test_data):
    menu_item_id = test_data["menu_items1"][0].id
    client.post(
        f"/api/carts/activate?restaurant_id={test_data['restaurant1'].id}",
        headers={"X-Token": test_data["session"].token},
    )

    add_response = client.post(
        "/api/carts/add",
        headers={"X-Token": test_data["session"].token},
        json={"menu_item_id": str(menu_item_id), "quantity": 2},
    )

    assert add_response.status_code == status.HTTP_201_CREATED

    delete_response = client.delete(
        f"/api/carts/{menu_item_id}",
        headers={"X-Token": test_data["session"].token},
    )

    assert delete_response.status_code == status.HTTP_204_NO_CONTENT

    get_request = client.get(
        "/api/carts/",
        headers={"X-Token": test_data["session"].token},
    )
    cart_items = get_request.json()["items"]
    assert len(cart_items) == 0


def test_remove_item_not_in_cart(test_data):
    client.post(
        f"/api/carts/activate?restaurant_id={test_data['restaurant1'].id}",
        headers={"X-Token": test_data["session"].token},
    )

    delete_response = client.delete(
        f"/api/carts/{ULID()}",
        headers={"X-Token": test_data["session"].token},
    )

    assert delete_response.status_code == status.HTTP_404_NOT_FOUND


def test_update_item_quantity(test_data):
    menu_item_id = test_data["menu_items1"][0].id

    client.post(
        f"/api/carts/activate?restaurant_id={test_data['restaurant1'].id}",
        headers={"X-Token": test_data["session"].token},
    )

    add_response = client.post(
        "/api/carts/add",
        headers={"X-Token": test_data["session"].token},
        json={"menu_item_id": str(menu_item_id), "quantity": 1},
    )

    client.patch(
        "/api/carts/{add_response.json()['id']}",
        headers={"X-Token": test_data["session"].token},
        json={"quantity": 2},
    )

    get_request = client.get(
        "/api/carts/",
        headers={"X-Token": test_data["session"].token},
    )

    assert get_request.status_code == status.HTTP_200_OK
    assert str(menu_item_id) in get_request.json()["items"]


def test_add_negative_item_quantity_fails(test_data):
    client.post(
        f"/api/carts/activate?restaurant_id={test_data['restaurant1'].id}",
        headers={"X-Token": test_data["session"].token},
    )

    add_response = client.post(
        "/api/carts/add",
        headers={"X-Token": test_data["session"].token},
        json={"menu_item_id": str(test_data["menu_items1"][0].id), "quantity": -1},
    )

    assert add_response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_update_negative_item_quantity_fails(test_data):
    menu_item_id = test_data["menu_items1"][0].id
    client.post(
        f"/api/carts/activate?restaurant_id={test_data['restaurant1'].id}",
        headers={"X-Token": test_data["session"].token},
    )

    client.post(
        "/api/carts/add",
        headers={"X-Token": test_data["session"].token},
        json={"menu_item_id": str(menu_item_id), "quantity": 1},
    )

    patch_response = client.patch(
        "/api/carts/{menu_item_id}",
        headers={"X-Token": test_data["session"].token},
        json={"quantity": -1},
    )

    assert patch_response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
