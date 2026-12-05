import importlib
import uuid
from datetime import UTC, datetime, timedelta

import pytest
from dotenv import find_dotenv, load_dotenv
from pydantic import BaseModel

load_dotenv("tests/.env.test")

from fastapi.testclient import TestClient

from app.models.cart import Cart  # noqa: E402
from app.models.menu import Menu  # noqa: E402
from app.models.menu_item import MenuItem  # noqa: E402
from app.models.order import Order, OrderStatus  # noqa: E402
from app.models.restaurant import Restaurant  # noqa: E402
from app.models.role import RoleName  # noqa: E402
from app.models.session import Session  # noqa: E402
from app.models.user import User  # noqa: E402
from app.repositories.cart import carts as cart_repo  # noqa: E402
from app.repositories.favorite import favourites as favourites_repo  # noqa: E402
from app.repositories.order import orders as order_repo  # noqa: E402
from app.repositories.repo import Id  # noqa: E402
from app.server import app
from app.services import auth as auth_service  # noqa: E402
from app.services import cart as cart_service  # noqa: E402
from app.services import delivery as delivery_service  # noqa: E402
from app.services import fulfillment as fulfillment_service  # noqa: E402
from app.services import menu as menu_service  # noqa: E402
from app.services import menu_item as menu_item_service  # noqa: E402
from app.services import order as order_service  # noqa: E402
from app.services import restaurant as restaurant_service  # noqa: E402
from app.services import role as role_service  # noqa: E402
from app.services import session as session_service  # noqa: E402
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
        session = session_service.create_session(user.id)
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
    Helpers.wipe_repos("user", "session", "role", "restaurant", "menu", "order", "cart")


class AllDressed(BaseModel):
    """
    Test fixture that creates a fully-dressed database state,
    mostly using service methods.

    This includes:
    - 8 users (1 admin, 2 restaurateurs, 5 customers)
    - 8 sessions (one for each user)
    - 4 restaurants
    - 7 menus
    - 12 menu items
    - 3 carts
    - 20 orders

    Uses generic example names/data.
    """

    now: datetime
    users: dict[Id, User]
    sessions: dict[Id, Session]
    restaurants: dict[Id, Restaurant]
    menus: dict[Id, tuple[Menu, dict[Id, MenuItem]]]
    carts: dict[Id, Cart]
    orders: dict[Id, Order]

    @staticmethod
    def mock() -> "AllDressed":
        # "AVeryStr0ngPassw0rd!" hashed
        password_hash = b"$2b$12$fuwt7LndvSSufxkgphaaEeLMD4/idE1ULAP2hqoOTWB9L2clq0DHO"

        # 8 users (1 admin, 2 restaurateurs, 5 customers)
        user_specs: list[tuple[str, str, RoleName]] = [
            ("nadia_okafor", "nadia.okafor@example.com", RoleName.admin),
            ("marco_bellini", "marco.bellini@example.com", RoleName.restaurateur),
            ("hana_takahashi", "hana.takahashi@example.com", RoleName.restaurateur),
            ("liam_callahan", "liam.callahan@example.com", RoleName.customer),
            ("priya_nair", "priya.nair@example.com", RoleName.customer),
            ("tomas_herrera", "tomas.herrera@example.com", RoleName.customer),
            ("chloe_beaumont", "chloe.beaumont@example.com", RoleName.customer),
            ("devon_brooks", "devon.brooks@example.com", RoleName.customer),
        ]

        users_by_id: dict[Id, User] = {}
        users_by_name: dict[str, User] = {}
        sessions_by_id: dict[Id, Session] = {}

        for username, email, role in user_specs:
            if role == RoleName.admin:
                created_user = user_service.register_user(
                    username,
                    email,
                    "dummy parameter",
                    dangerously_set_password_hash=password_hash,
                )
                role_service.assign_role(created_user.id, RoleName.admin)
            else:
                created_user = user_service.register_user(
                    username,
                    email,
                    "dummy parameter",
                    role=role,
                    dangerously_set_password_hash=password_hash,
                )

            users_by_id[created_user.id] = created_user
            users_by_name[username] = created_user

            # 8 sessions (one for each user)
            session = session_service.create_session(created_user.id)
            sessions_by_id[session.id] = session

        # specify restaurants, their menus, and the menu items
        # 4 restaurants, 7 menus, 12 menu items
        restaurant_specs: list[
            tuple[str, str, str, list[tuple[str, list[tuple[str, float]]]]]
        ] = [
            (
                "marco_bellini",
                "Trattoria Bellini",
                "418 Cedar Ridge Ave",
                [
                    (
                        "Handmade Pasta",
                        [
                            ("Truffle Mushroom Tagliatelle", 19.50),
                            ("Spicy Vodka Rigatoni", 16.00),
                        ],
                    ),
                    (
                        "Wood-Fired Pizzas",
                        [
                            ("Margherita Di Bufala", 15.00),
                            ("Prosciutto & Arugula Pie", 18.50),
                        ],
                    ),
                ],
            ),
            (
                "marco_bellini",
                "Harbor & Hearth Bakery",
                "82 Marina Walk",
                [
                    (
                        "Morning Pastries",
                        [
                            ("Cardamom Morning Bun", 5.50),
                            ("Almond Croissant", 6.25),
                        ],
                    ),
                    (
                        "Artisan Sandwiches",
                        [
                            ("Smoked Turkey Focaccia", 13.75),
                            ("Roasted Squash Melt", 12.50),
                        ],
                    ),
                ],
            ),
            (
                "hana_takahashi",
                "Kitsune Izakaya",
                "205 Lantern Lane",
                [
                    (
                        "Ramen & Rice Bowls",
                        [
                            ("Black Garlic Tonkotsu Ramen", 17.00),
                            ("Crispy Katsu Curry Bowl", 16.50),
                        ],
                    ),
                    (
                        "Small Plates",
                        [
                            ("Pan-Seared Pork Gyoza", 8.50),
                        ],
                    ),
                ],
            ),
            (
                "hana_takahashi",
                "Yuzu Matcha House",
                "910 Blossom Blvd",
                [
                    (
                        "Signature Drinks",
                        [
                            ("Iced Ceremonial Matcha Latte", 6.75),
                        ],
                    ),
                ],
            ),
        ]

        restaurants_by_id: dict[Id, Restaurant] = {}
        restaurants_by_name: dict[str, Restaurant] = {}
        menus_by_id: dict[Id, tuple[Menu, dict[Id, MenuItem]]] = {}
        items_by_name: dict[str, MenuItem] = {}

        for owner_name, rest_name, address, menu_specs in restaurant_specs:
            restaurant = restaurant_service.create_restaurant(
                users_by_name[owner_name].id, rest_name, address
            )
            restaurants_by_id[restaurant.id] = restaurant
            restaurants_by_name[rest_name] = restaurant

            for menu_name, item_specs in menu_specs:
                menu = menu_service.create_menu(restaurant.id, menu_name)
                menu_items_by_id: dict[Id, MenuItem] = {}

                for item_name, price in item_specs:
                    item = menu_item_service.create_menu_item(menu.id, item_name, price)
                    menu_items_by_id[item.id] = item
                    items_by_name[item_name] = item

                menus_by_id[menu.id] = (menu, menu_items_by_id)

        # all timestamps will be relative to this time, which is "now"
        # december 1st, 2026 at 2:45 PM UTC
        now = datetime(2026, 12, 1, 14, 45, tzinfo=UTC)

        # 20 orders from 5 customers to 4 restaurants
        # covers all order statuses
        order_specs: list[
            tuple[str, str, list[tuple[str, int]], OrderStatus, timedelta]
        ] = [
            # Trattoria Bellini (7 orders)
            (
                "liam_callahan",
                "Trattoria Bellini",
                [("Truffle Mushroom Tagliatelle", 2), ("Margherita Di Bufala", 1)],
                OrderStatus.delivered,
                timedelta(days=19),
            ),
            (
                "priya_nair",
                "Trattoria Bellini",
                [("Spicy Vodka Rigatoni", 1), ("Prosciutto & Arugula Pie", 1)],
                OrderStatus.delivered,
                timedelta(days=15),
            ),
            (
                "tomas_herrera",
                "Trattoria Bellini",
                [("Truffle Mushroom Tagliatelle", 1), ("Spicy Vodka Rigatoni", 2)],
                OrderStatus.delivered,
                timedelta(days=11),
            ),
            (
                "chloe_beaumont",
                "Trattoria Bellini",
                [("Margherita Di Bufala", 2)],
                OrderStatus.cancelled,
                timedelta(days=8),
            ),
            (
                "devon_brooks",
                "Trattoria Bellini",
                [
                    ("Prosciutto & Arugula Pie", 1),
                    ("Truffle Mushroom Tagliatelle", 1),
                ],
                OrderStatus.out_for_delivery,
                timedelta(days=3),
            ),
            (
                "liam_callahan",
                "Trattoria Bellini",
                [("Spicy Vodka Rigatoni", 1)],
                OrderStatus.ready,
                timedelta(days=1),
            ),
            (
                "priya_nair",
                "Trattoria Bellini",
                [("Margherita Di Bufala", 1), ("Prosciutto & Arugula Pie", 2)],
                OrderStatus.placed,
                timedelta(hours=2),
            ),
            # Harbor & Hearth Bakery (6 orders)
            (
                "tomas_herrera",
                "Harbor & Hearth Bakery",
                [("Cardamom Morning Bun", 2), ("Almond Croissant", 2)],
                OrderStatus.delivered,
                timedelta(days=18),
            ),
            (
                "chloe_beaumont",
                "Harbor & Hearth Bakery",
                [("Smoked Turkey Focaccia", 1), ("Almond Croissant", 1)],
                OrderStatus.delivered,
                timedelta(days=14),
            ),
            (
                "devon_brooks",
                "Harbor & Hearth Bakery",
                [("Roasted Squash Melt", 2)],
                OrderStatus.delivered,
                timedelta(days=9),
            ),
            (
                "liam_callahan",
                "Harbor & Hearth Bakery",
                [("Smoked Turkey Focaccia", 1), ("Cardamom Morning Bun", 1)],
                OrderStatus.cancelled,
                timedelta(days=6),
            ),
            (
                "priya_nair",
                "Harbor & Hearth Bakery",
                [("Almond Croissant", 3), ("Roasted Squash Melt", 1)],
                OrderStatus.out_for_delivery,
                timedelta(days=2),
            ),
            (
                "tomas_herrera",
                "Harbor & Hearth Bakery",
                [("Smoked Turkey Focaccia", 2)],
                OrderStatus.placed,
                timedelta(hours=4),
            ),
            # Kitsune Izakaya (4 orders)
            (
                "chloe_beaumont",
                "Kitsune Izakaya",
                [("Black Garlic Tonkotsu Ramen", 2), ("Pan-Seared Pork Gyoza", 1)],
                OrderStatus.delivered,
                timedelta(days=17),
            ),
            (
                "devon_brooks",
                "Kitsune Izakaya",
                [("Crispy Katsu Curry Bowl", 1), ("Pan-Seared Pork Gyoza", 2)],
                OrderStatus.delivered,
                timedelta(days=12),
            ),
            (
                "liam_callahan",
                "Kitsune Izakaya",
                [("Black Garlic Tonkotsu Ramen", 1), ("Crispy Katsu Curry Bowl", 1)],
                OrderStatus.cancelled,
                timedelta(days=5),
            ),
            (
                "priya_nair",
                "Kitsune Izakaya",
                [("Black Garlic Tonkotsu Ramen", 2), ("Pan-Seared Pork Gyoza", 2)],
                OrderStatus.ready,
                timedelta(hours=12),
            ),
            # Yuzu Matcha House (3 orders)
            (
                "tomas_herrera",
                "Yuzu Matcha House",
                [("Iced Ceremonial Matcha Latte", 2)],
                OrderStatus.delivered,
                timedelta(days=16),
            ),
            (
                "chloe_beaumont",
                "Yuzu Matcha House",
                [("Iced Ceremonial Matcha Latte", 1)],
                OrderStatus.delivered,
                timedelta(days=7),
            ),
            (
                "devon_brooks",
                "Yuzu Matcha House",
                [("Iced Ceremonial Matcha Latte", 3)],
                OrderStatus.placed,
                timedelta(hours=1),
            ),
        ]

        orders_by_id: dict[Id, Order] = {}

        for customer_name, rest_name, order_items, status, age in order_specs:
            customer_id = users_by_name[customer_name].id
            restaurant_id = restaurants_by_name[rest_name].id

            cart_service.activate_cart(customer_id, restaurant_id)
            for item_name, quantity in order_items:
                cart_service.add_item_to_cart(
                    customer_id, items_by_name[item_name].id, quantity
                )

            order = fulfillment_service.checkout(customer_id)

            if status == OrderStatus.cancelled:
                order = order_service.cancel_order(order.id)
            else:
                flow_states = [
                    OrderStatus.confirmed,
                    OrderStatus.preparing,
                    OrderStatus.ready,
                    OrderStatus.out_for_delivery,
                    OrderStatus.delivered,
                ]
                for step in flow_states:
                    if order.status == status:
                        break
                    order = order_service.set_order_status(order.id, step)

            # repo-level call to give each order a now-relative timestamp
            order = order_repo.update(id=order.id, updated_at=now - age)
            orders_by_id[order.id] = order

        # clear empty carts left behind by checkout before creating the 3 active carts
        cart_repo.delete_all()

        # 3 active carts
        cart_specs: list[tuple[str, str, list[tuple[str, int]]]] = [
            (
                "liam_callahan",
                "Trattoria Bellini",
                [("Truffle Mushroom Tagliatelle", 1), ("Margherita Di Bufala", 2)],
            ),
            (
                "priya_nair",
                "Kitsune Izakaya",
                [("Black Garlic Tonkotsu Ramen", 2)],
            ),
            (
                "chloe_beaumont",
                "Harbor & Hearth Bakery",
                [("Cardamom Morning Bun", 3), ("Smoked Turkey Focaccia", 1)],
            ),
        ]

        carts_by_id: dict[Id, Cart] = {}

        for customer_name, rest_name, cart_items in cart_specs:
            customer_id = users_by_name[customer_name].id
            restaurant_id = restaurants_by_name[rest_name].id

            cart = cart_service.activate_cart(customer_id, restaurant_id)
            for item_name, quantity in cart_items:
                cart = cart_service.add_item_to_cart(
                    customer_id, items_by_name[item_name].id, quantity
                )

            carts_by_id[cart.id] = cart

        return AllDressed(
            now=now,
            users=users_by_id,
            sessions=sessions_by_id,
            restaurants=restaurants_by_id,
            menus=menus_by_id,
            carts=carts_by_id,
            orders=orders_by_id,
        )

    @staticmethod
    def wipe() -> None:
        Helpers.wipe_repos(
            "user",
            "session",
            "role",
            "restaurant",
            "menu",
            "menu_item",
            "cart",
            "order",
        )


@pytest.fixture
def all_dressed():
    yield AllDressed.mock()
    AllDressed.wipe()
