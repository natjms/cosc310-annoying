from typing import Annotated

from pydantic import AfterValidator, BaseModel
from ulid import ULID

from app import validators as v


class Menu(BaseModel):
    id: ULID
    restaurant_id: ULID
    name: str
    is_active: bool = True


class PostMenuRequest(BaseModel):
    restaurant_id: ULID
    name: Annotated[str, AfterValidator(v.nonempty_string)]


class PatchMenuRequest(BaseModel):
    name: Annotated[str | None, AfterValidator(v.nonempty_string)]
    is_active: bool | None = None
