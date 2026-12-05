from typing import Annotated

from pydantic import AfterValidator, BaseModel
from ulid import ULID

from app import validators as v

class Restaurant(BaseModel):
    id: ULID
    owner_id: ULID
    name: str
    address: str
    is_active: bool = True


class PostRestaurantRequest(BaseModel):
    owner_id: ULID
    address: str
    name: str


class PatchRestaurantRequest(BaseModel):
    name: Annotated[str | None, AfterValidator(v.coerce_empty_string_to_none)] = None
    address: Annotated[str | None, AfterValidator(v.coerce_empty_string_to_none)] = None
