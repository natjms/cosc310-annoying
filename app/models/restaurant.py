from pydantic import BaseModel
from ulid import ULID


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
    name: str | None = None
    address: str | None = None
