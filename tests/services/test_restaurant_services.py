import pytest
from ulid import ULID

from app.exceptions import MissingValueException
from app.repositories.restaurant import restaurants as restaurant_repo
from app.services import restaurant as restaurant_service
from app.services import user as user_service


def test_create_and_get_single_restaurant(full_restaurant):
    new_restaurant = restaurant_service.create_restaurant(
        owner_id=full_restaurant["user"].id,
        name="New Restaurant",
        address="123 Address Street",
    )
    retrieved_restaurant = restaurant_service.find_restaurant_by_id(new_restaurant.id)

    assert new_restaurant.id == retrieved_restaurant.id

    restaurant_repo.delete(id=new_restaurant.id)


def test_create_restaurant_with_invalid_owner_fails():
    with pytest.raises(MissingValueException):
        restaurant_service.create_restaurant(
            owner_id=ULID(), name="New Restaurant", address="123 Address Street"
        )


def test_retrieve_single_restaurant(full_restaurant):
    assert (
        restaurant_service.find_restaurant_by_id(full_restaurant["restaurant"].id)
        == full_restaurant["restaurant"]
    )


def test_retrieve_nonexistent_restaurant_raises(full_restaurant):
    with pytest.raises(MissingValueException):
        restaurant_service.find_restaurant_by_id(ULID())


def test_list_all_restaurants_with_create(full_restaurant):
    # There's only been one created initially in the full_restaurant fixture
    all_restaurants = restaurant_service.list_all_restaurants()
    assert len(all_restaurants) == 1

    new_restaurant = restaurant_service.create_restaurant(
        owner_id=full_restaurant["user"].id,
        name="New Restaurant",
        address="123 Address Street",
    )
    all_restaurants = restaurant_service.list_all_restaurants()
    assert len(all_restaurants) == 2

    restaurant_repo.delete(id=new_restaurant.id)


def test_search_restaurants(full_restaurant):
    new_restaurant = restaurant_service.create_restaurant(
        owner_id=full_restaurant["user"].id,
        name="777",
        address="123 Address Street",
    )
    search_results = restaurant_service.search_restaurants("777")
    assert len(search_results) == 1

    restaurant_repo.delete(id=new_restaurant.id)


def test_search_restaurants_with_non_matching_query(full_restaurant):
    search_results = restaurant_service.search_restaurants("777")
    assert len(search_results) == 0


def test_update_restaurant_name(full_restaurant):
    updated_restaurant = restaurant_service.update_restaurant(
        full_restaurant["restaurant"].id, {"name": "Updated Name"}
    )
    retrieved_restaurant = restaurant_service.find_restaurant_by_id(
        full_restaurant["restaurant"].id
    )
    assert updated_restaurant.name == retrieved_restaurant.name


def test_update_restaurant_owner(full_restaurant):
    new_user = user_service.register_user(
        "new_owner", "new_owner@example.com", "password"
    )
    updated_restaurant = restaurant_service.update_restaurant(
        full_restaurant["restaurant"].id, {"owner_id": new_user.id}
    )
    retrieved_restaurant = restaurant_service.find_restaurant_by_id(
        full_restaurant["restaurant"].id
    )
    assert updated_restaurant.owner_id == retrieved_restaurant.owner_id


def test_update_restaurant_owner_to_nonexistent_owner(full_restaurant):
    with pytest.raises(MissingValueException):
        updated_restaurant = restaurant_service.update_restaurant(
            full_restaurant["restaurant"].id, {"owner_id": ULID()}
        )
