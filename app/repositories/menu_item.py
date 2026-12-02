from app.models.menu_item import MenuItem
from app.repositories.repo import Repo

menu_items = Repo(
    "menuitems", MenuItem, indexed_fields=["menu_id", "restaurant_id", "is_active"]
)
