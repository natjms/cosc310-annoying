from ulid import ULID

from app.exceptions import MissingValueException, ResourceConflictException
from app.models.favourite import Favourite
from app.repositories.favorite import favourites
from app.repositories.repo import UniqueError


def add_favourite(user_id: ULID, restaurant_id: ULID) -> Favourite:
    try:
        existing_fav = favourites.unique(user_id=user_id, restaurant_id=restaurant_id)
        return existing_fav
    except UniqueError:
        pass

    return favourites.create(user_id=user_id, restaurant_id=restaurant_id)


def remove_favourite(user_id: ULID, restaurant_id: ULID) -> None:
    try:
        fav = favourites.unique(user_id=user_id, restaurant_id=restaurant_id)
        favourites.delete(id=fav.id)
    except UniqueError:
        raise MissingValueException("favourite not found")


def list_user_favourites(user_id: ULID) -> list[Favourite]:
    return favourites.select(user_id=user_id)
