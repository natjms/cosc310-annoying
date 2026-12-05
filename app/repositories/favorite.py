from app.models.favourite import Favourite
from app.repositories.repo import Repo

favourites = Repo("favourites", Favourite, indexed_fields=["user_id", "restaurant_id"])
