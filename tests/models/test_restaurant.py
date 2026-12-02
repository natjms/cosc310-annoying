import pytest
from pydantic import ValidationError
from ulid import ULID

from app.models.restaurant import Restaurant


def test_restaurant_valid():
    rest_id = ULID()
    owner_id = ULID()
    rest = Restaurant(
        id=rest_id, owner_id=owner_id, name="McDonalds", address="123 Address Street"
    )

    assert rest.id == rest_id
    assert rest.owner_id == owner_id
    assert rest.name == "McDonalds"


def test_restaurant_defaults():
    rest = Restaurant(
        id=ULID(), owner_id=ULID(), name="Void", address="123 Address Street"
    )
    assert rest.is_active is True


def test_restaurant_missing_name():
    with pytest.raises(ValidationError):
        Restaurant(id=ULID(), owner_id=ULID())
