from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel
from ulid import ULID

from app.models.address import Address

from .order_item import OrderItem


class OrderStatus(StrEnum):
    placed = "placed"
    confirmed = "confirmed"
    preparing = "preparing"
    # states after this are not cancellable
    ready = "ready"
    out_for_delivery = "out_for_delivery"
    delivered = "delivered"
    # this one is a special state
    cancelled = "cancelled"


class OrderStatusChanges(BaseModel):
    status: OrderStatus
    changed_at: datetime


# look up table
ORDER_STATE_TRANSITIONS: dict[OrderStatus, set[OrderStatus]] = {
    OrderStatus.placed: {OrderStatus.confirmed, OrderStatus.cancelled},
    OrderStatus.confirmed: {OrderStatus.preparing, OrderStatus.cancelled},
    OrderStatus.preparing: {OrderStatus.ready},
    OrderStatus.ready: {OrderStatus.out_for_delivery},
    OrderStatus.out_for_delivery: {OrderStatus.delivered},
    OrderStatus.delivered: set(),
    OrderStatus.cancelled: set(),
}


class Order(BaseModel):
    id: ULID
    updated_at: datetime
    user_id: ULID
    restaurant_id: ULID | None
    is_active: bool = True
    items: dict[ULID, OrderItem] = {}
    status: OrderStatus = OrderStatus.placed
    status_history: list[OrderStatusChanges] = []
    delivery_address: Address | None = None
    total_price: float = 0
    driver_id: ULID | None = None


class PatchOrderRequest(BaseModel):
    status: OrderStatus
