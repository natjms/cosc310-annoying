from pydantic.main import BaseModel
from ulid import ULID


class Favourite(BaseModel):
    id: ULID
    user_id: ULID
    restaurant_id: ULID
