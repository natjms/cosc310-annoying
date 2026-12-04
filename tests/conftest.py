import importlib
import uuid

import pytest
from dotenv import find_dotenv, load_dotenv

load_dotenv("tests/.env.test")

from fastapi.testclient import TestClient

from app.server import app
from app.services import auth as auth_service  # noqa: E402
from app.services import cart as cart_service  # noqa: E402
from app.services import delivery as delivery_service  # noqa: E402
from app.services import fulfillment as fulfillment_service  # noqa: E402
from app.services import menu as menu_service  # noqa: E402
from app.services import menu_item as menu_item_service  # noqa: E402
from app.services import restaurant as restaurant_service  # noqa: E402
from app.services import user as user_service  # noqa: E402


def pytest_configure(config):
    load_dotenv("tests/.env.test")
    return config


class Helpers:
    @staticmethod
    def unique_string():
        return str(uuid.uuid4()).replace("-", "")

    @staticmethod
    def mock_user(role):
        # "AVeryStr0ngPassw0rd!" hashed
        password_hash = b"$2b$12$fuwt7LndvSSufxkgphaaEeLMD4/idE1ULAP2hqoOTWB9L2clq0DHO"
        name = f"mock{Helpers.unique_string()}"

        return user_service.register_user(
            name,
            f"{name}@example.com",
            "dummy parameter",
            dangerously_set_password_hash=password_hash,
            role=role,
        )

    @staticmethod
    def mock_user_and_session(role):
        user = Helpers.mock_user(role)
        session = auth_service.log_in(user.username, "AVeryStr0ngPassw0rd!")
        return {"user": user, "session": session}

    @staticmethod
    def mock_full_restaurant():
        data = Helpers.mock_user_and_session("restaurateur")
        user = data["user"]
        session = data["session"]
        restaurant = restaurant_service.create_restaurant(
            user.id, "Test Restaurant", "123 Address Street"
        )
        menu = menu_service.create_menu(restaurant.id, "Test Menu")
        menu_items = [
            menu_item_service.create_menu_item(menu.id, "Test Menu Item 1", 5.00),
            menu_item_service.create_menu_item(menu.id, "Test Menu Item 2", 5.00),
            menu_item_service.create_menu_item(menu.id, "Test Menu Item 3", 5.00),
        ]

        return {
            "user": user,
            "session": session,
            "restaurant": restaurant,
            "menu": menu,
            "menu_items": menu_items,
        }

    @staticmethod
    def mock_full_checkout():
        full_restaurant = Helpers.mock_full_restaurant()
        customer = Helpers.mock_user_and_session("customer")
        cart_service.activate_cart(
            customer["user"].id, full_restaurant["restaurant"].id
        )
        cart_service.add_item_to_cart(
            customer["user"].id, full_restaurant["menu_items"][0].id, 1
        )
        order1 = fulfillment_service.checkout(customer["user"].id)

        cart_service.add_item_to_cart(
            customer["user"].id, full_restaurant["menu_items"][1].id, 1
        )
        order2 = fulfillment_service.checkout(customer["user"].id)

        return {
            "full_restaurant": full_restaurant,
            "customer": customer,
            "orders": [order1, order2],
        }

    @staticmethod
    def wipe_repos(*repo_names):
        for repo_name in repo_names:
            repo = getattr(
                importlib.import_module(f"app.repositories.{repo_name}"),
                f"{repo_name}s",
            )
            repo.delete_all()


@pytest.fixture
def helpers():
    return Helpers


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def user():
    yield Helpers.mock_user("customer")
    Helpers.wipe_repos("user", "role", "session")


@pytest.fixture
def customer():
    yield Helpers.mock_user_and_session("customer")
    Helpers.wipe_repos("user", "role", "session")


@pytest.fixture
def full_restaurant():
    yield Helpers.mock_full_restaurant()
    Helpers.wipe_repos("user", "session", "role", "restaurant", "menu", "menu_item")


@pytest.fixture
def full_checkout():
    yield Helpers.mock_full_checkout()
    Helpers.wipe_repos(
        "user",
        "session",
        "role",
        "restaurant",
        "menu",
        "menu_item",
        "order",
        "cart",
    )
