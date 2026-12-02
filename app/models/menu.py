from pydantic import BaseModel
from ulid import ULID


class Menu(BaseModel):
    id: ULID
    restaurant_id: ULID
    name: str
    is_active: bool = True


class PostMenuRequest(BaseModel):
    restaurant_id: ULID
    name: str


class PatchMenuRequest(BaseModel):
    name: str | None = None
    is_active: bool | None = None
