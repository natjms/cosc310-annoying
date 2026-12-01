from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel
from ulid import ULID

from .order_item import OrderItem


class OrderStatus(StrEnum):
    pending = "pending"
    awaiting_deliverer = "awaiting_deliverer"
    out_for_delivery = "out_for_delivery"
    delivered = "delivered"
    cancelled = "cancelled"


class Order(BaseModel):
    id: ULID
    updated_at: datetime
    user_id: ULID
    restaurant_id: ULID | None
    is_active: bool = True
    items: dict[ULID, OrderItem] = {}
    status: OrderStatus = OrderStatus.pending
    total_price: float = 0


class PatchOrderRequest(BaseModel):
    status: OrderStatus
