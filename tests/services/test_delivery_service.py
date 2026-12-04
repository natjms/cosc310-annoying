import pytest
from ulid import ULID

from app.exceptions import MissingValueException
from app.repositories.delivery import drivers
from app.services import delivery as delivery_service
from tests.conftest import Helpers


@pytest.fixture(autouse=True)
def wipe_drivers_before_tests():
    drivers.delete_all()
    yield


def test_create_and_get_driver():
    driver = delivery_service.create_driver("Ryan Gosling")
    retrieved = delivery_service.get_driver(driver.id)
    assert retrieved.name == "Ryan Gosling"


def test_get_nonexistent_deliverer_raises():
    with pytest.raises(MissingValueException):
        delivery_service.get_driver(ULID())
