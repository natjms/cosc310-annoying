import pytest
from ulid import ULID

from app.exceptions import ConstraintViolationException, MissingValueException
from app.repositories import menu
from app.services import cart as cart_service
from app.services import menu_item as menu_item_service


@pytest.fixture
def full_restaurant2(full_restaurant):
    return full_restaurant


def test_get_cart_without_active_cart(full_restaurant, user):
    with pytest.raises(MissingValueException):
        cart_service.get_active_cart(user.id)


def test_cart_get_add_delete(full_restaurant, user):
    menu_item_id = full_restaurant["menu_items"][0].id

    cart_service.activate_cart(user.id, full_restaurant["restaurant"].id)
    cart = cart_service.get_active_cart(user.id)
    assert len(cart.items) == 0

    cart_service.add_item_to_cart(user.id, menu_item_id, 1)
    cart = cart_service.get_active_cart(user.id)
    assert len(cart.items) == 1
    assert cart.items[menu_item_id].menu_item_id == menu_item_id

    cart_service.remove_item_from_cart(user.id, menu_item_id)
    cart = cart_service.get_active_cart(user.id)
    assert len(cart.items) == 0


def test_add_item_to_cart_that_doesnt_exist(full_restaurant, user):
    cart_service.activate_cart(user.id, full_restaurant["restaurant"].id)

    with pytest.raises(MissingValueException):
        cart_service.add_item_to_cart(user.id, ULID(), 1)


def test_add_item_to_cart_from_other_restaurant_fails(
    full_restaurant, full_restaurant2, user
):
    cart_service.activate_cart(user.id, full_restaurant["restaurant"].id)

    with pytest.raises(ConstraintViolationException):
        cart_service.add_item_to_cart(user.id, full_restaurant2["menu_items"][0].id, 1)


def test_add_deactivated_item_to_cart(full_restaurant, user):
    cart_service.activate_cart(user.id, full_restaurant["restaurant"].id)
    menu_item_service.deactivate_menu_item(
        full_restaurant["menu"].id, full_restaurant["menu_items"][0].id
    )

    with pytest.raises(ConstraintViolationException):
        cart_service.add_item_to_cart(user.id, full_restaurant["menu_items"][0].id, 1)


def test_add_menu_item_twice(full_restaurant, user):
    menu_item_id = full_restaurant["menu_items"][0].id

    cart_service.activate_cart(user.id, full_restaurant["restaurant"].id)
    cart_service.add_item_to_cart(user.id, menu_item_id, 2)
    cart_service.add_item_to_cart(user.id, menu_item_id, 3)

    cart = cart_service.get_active_cart(user.id)
    assert len(cart.items) == 1
    assert cart.items[menu_item_id].quantity == 5


def test_clear_cart(full_restaurant, user):
    menu_item_id = full_restaurant["menu_items"][0].id

    cart_service.activate_cart(user.id, full_restaurant["restaurant"].id)
    cart_service.add_item_to_cart(user.id, full_restaurant["menu_items"][0].id, 1)
    cart_service.add_item_to_cart(user.id, full_restaurant["menu_items"][1].id, 1)
    cart_service.clear_cart(user.id)

    cart = cart_service.get_active_cart(user.id)
    assert len(cart.items) == 0


def test_clear_empty_cart_does_nothing(full_restaurant, user):
    cart_service.activate_cart(user.id, full_restaurant["restaurant"].id)

    cart = cart_service.get_active_cart(user.id)
    assert len(cart.items) == 0

    cart_service.clear_cart(user.id)

    cart = cart_service.get_active_cart(user.id)
    assert len(cart.items) == 0


def test_update_cart_item(full_restaurant, user):
    menu_item_id = full_restaurant["menu_items"][0].id
    cart_service.activate_cart(user.id, full_restaurant["restaurant"].id)

    cart_service.add_item_to_cart(user.id, menu_item_id, 1)
    cart_service.update_cart_item(user.id, menu_item_id, 2)
    cart = cart_service.get_active_cart(user.id)
    assert cart.items[menu_item_id].quantity == 2


def test_update_cart_item_to_zero_deletes_it(full_restaurant, user):
    menu_item_id = full_restaurant["menu_items"][0].id
    cart_service.activate_cart(user.id, full_restaurant["restaurant"].id)

    cart_service.add_item_to_cart(user.id, menu_item_id, 1)
    cart_service.update_cart_item(user.id, menu_item_id, 0)
    cart = cart_service.get_active_cart(user.id)
    assert len(cart.items) == 0
