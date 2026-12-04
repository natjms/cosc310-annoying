from ulid import ULID

from app.exceptions import MissingValueException
from app.models.delivery import Driver
from app.repositories.delivery import drivers
from app.repositories.repo import UniqueError


def create_driver(name: str) -> Driver:
    return drivers.create(name=name, is_active=True)


def get_driver(driver_id: ULID | str) -> Driver:
    try:
        return drivers.unique(id=driver_id)
    except UniqueError:
        raise MissingValueException("driver not found")


def list_driver(include_inactive: bool = False) -> list[Driver]:
    if include_inactive:
        return drivers.select()
    return drivers.select(is_active=False)


def update_driver(driver_id: ULID | str, changes: dict) -> Driver:
    driver = get_driver(driver_id)
    # changes set
    # return


def deactivate_driver(driver_id: ULID | str) -> Driver:
    return update_driver(driver_id, {"is_active": False})
