from ulid import ULID

from app.exceptions import MissingValueException
from app.models.restaurant import Restaurant
from app.repositories.repo import UniqueError
from app.repositories.restaurant import restaurants
from app.repositories.user import users


# nts: should check is_active
def list_all_restaurants() -> list[Restaurant]:
    return restaurants.select()


def find_restaurant_by_id(restaurant_id: ULID | str) -> Restaurant:
    try:
        return restaurants.unique(id=restaurant_id)
    except UniqueError:
        raise MissingValueException("The given restaurant does not exist")


# nts: restaurant names should be unique; they are indexed!!
# user check doesn't check if the user's an owner,
# only that they exist
def create_restaurant(owner_id: ULID | str, name: str) -> Restaurant:
    try:
        user = users.unique(id=owner_id)
    except UniqueError:
        raise MissingValueException("No user with the given ID exists")

    return restaurants.create(owner_id=owner_id, name=name)


# nts: probably a better way to do this.
# this should filter is_active at the very least
def search_restaurants(query: str) -> list[Restaurant]:
    all_restaurants = list_all_restaurants()
    query_lower = query.lower()
    return [r for r in all_restaurants if query_lower in r.name.lower()]


def update_restaurant(restaurant_id: str, data: dict) -> Restaurant:
    data = {k: v for k, v in data.items() if v is not None}
    if "owner_id" in data:
        try:
            user = users.unique(id=data["owner_id"])
        except UniqueError:
            raise MissingValueException("No user with the given ID exists")
    return restaurants.update(id=restaurant_id, **data)


# nts: same issue as the other deletes; needs to propagate
# changes to the menus/menu-items.
# also doesn't check ownership
def delete_restaurant(restaurant_id: str) -> None:
    restaurants.delete(id=restaurant_id)
