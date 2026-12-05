from fastapi import APIRouter

from .auth import router as auth_router
from .cart import router as cart_router
from .delivery import router as delivery_router
from .favourite import router as favourite_router
from .fulfillment import router as fulfillment_router
from .menu import router as menu_router
from .menu_item import router as menu_item_router
from .order import router as order_router
from .report import router as report_router
from .restaurant import router as restaurant_router
from .user import router as user_router

PREFIX = "/api"


api_router = APIRouter(prefix=PREFIX)

api_router.include_router(user_router)
api_router.include_router(auth_router)
api_router.include_router(restaurant_router)
api_router.include_router(menu_router)
api_router.include_router(menu_item_router)
api_router.include_router(cart_router)
api_router.include_router(menu_router)
api_router.include_router(order_router)
api_router.include_router(fulfillment_router)
api_router.include_router(report_router)
api_router.include_router(delivery_router)
api_router.include_router(favourite_router)
