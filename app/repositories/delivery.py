from app.models.delivery import Driver
from app.repositories.repo import Repo

drivers = Repo("driver", Driver, indexed_fields=["is_active"])
