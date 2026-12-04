from pydantic import BaseModel
from ulid import ULID


class Driver(BaseModel):
    id: ULID
    name: str
    is_active: bool = True
    is_busy: bool = False
