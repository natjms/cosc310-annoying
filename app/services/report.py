from abc import ABC, abstractmethod
from collections.abc import Iterable
from datetime import UTC, datetime, timezone
from typing import Final, override

from pydantic import BaseModel, Field, computed_field

from app.models.menu import Menu
from app.models.menu_item import MenuItem
from app.models.order import Order, OrderStatus
from app.models.order_item import OrderItem
from app.models.restaurant import Restaurant
from app.repositories.menu import menus
from app.repositories.menu_item import menu_items
from app.repositories.order import orders
from app.repositories.repo import Id
from app.repositories.restaurant import restaurants

PENDING_STATUSES: Final = frozenset(
    (OrderStatus.placed, OrderStatus.confirmed, OrderStatus.preparing)
)
DELIVERING_STATUSES: Final = frozenset(
    (
        OrderStatus.ready,
        OrderStatus.out_for_delivery,
    )
)
DONE_STATUSES: Final = frozenset((OrderStatus.delivered,))
CANCELLED_STATUSES: Final = frozenset((OrderStatus.cancelled,))

WIP_STATUSES: Final = frozenset(
    (
        *PENDING_STATUSES,
        *DELIVERING_STATUSES,
    )
)
OK_STATUSES: Final = frozenset(
    (
        *WIP_STATUSES,
        *DONE_STATUSES,
    )
)


class ReportItem(BaseModel):
    order: Order
    order_item: OrderItem
    menu: Menu
    menu_item: MenuItem

    @computed_field
    @property
    def total_quantity(self) -> int:
        return self.order_item.quantity

    @computed_field
    @property
    def total_revenue(self) -> float:
        return self.order_item.price_at_order_time * self.total_quantity

    def _as_id_tuple(self) -> tuple[Id, Id, Id, Id]:
        return (
            self.order.id,
            self.order_item.id,
            self.menu.id,
            self.menu_item.id,
        )

    def __hash__(self) -> int:
        return hash(self._as_id_tuple())

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, ReportItem):
            return False
        return self._as_id_tuple() == other._as_id_tuple()


class ReportMenuItemSum(BaseModel):
    menu: Menu
    menu_item: MenuItem

    materialized_items: set[ReportItem] = Field(exclude=True)

    @computed_field
    @property
    def name(self) -> str:
        return f"{self.menu.name} > {self.menu_item.name}"

    @computed_field
    @property
    def total_quantity(self) -> int:
        return sum(item.total_quantity for item in self.materialized_items)

    @computed_field
    @property
    def total_revenue(self) -> float:
        return sum(item.total_revenue for item in self.materialized_items)

    def __str__(self) -> str:
        return f"{self.name:<50}\tx{self.total_quantity}\t${self.total_revenue:.2f}"


class BaseReport(BaseModel, ABC):
    @computed_field
    @property
    @abstractmethod
    def report_title(self) -> str: ...

    @computed_field
    @property
    @abstractmethod
    def total_order_count(self) -> int: ...

    @abstractmethod
    def every_order(
        self,
        has_status: Iterable[OrderStatus] = OK_STATUSES,
    ) -> Iterable[tuple[Order, frozenset[ReportItem]]]: ...

    def every_order_item(
        self,
        has_status: Iterable[OrderStatus] = OK_STATUSES,
    ) -> Iterable[tuple[Order, ReportItem]]:
        for order, items in self.every_order(has_status=has_status):
            for item in items:
                for _ in range(0, item.order_item.quantity):
                    yield order, item

    def count_orders(self, has_status: Iterable[OrderStatus] = OK_STATUSES) -> int:
        return sum(1 for _ in self.every_order(has_status=has_status))

    @computed_field
    @property
    def order_count_pending(self) -> int:
        return self.count_orders(has_status=PENDING_STATUSES)

    @computed_field
    @property
    def order_count_wip(self) -> int:
        return self.count_orders(has_status=WIP_STATUSES)

    @computed_field
    @property
    def order_count_ok(self) -> int:
        return self.count_orders(has_status=OK_STATUSES)

    @computed_field
    @property
    def order_count_done(self) -> int:
        return self.count_orders(has_status=DONE_STATUSES)

    @computed_field
    @property
    def order_count_cancelled(self) -> int:
        return self.count_orders(has_status=CANCELLED_STATUSES)

    def calculate_total_revenue(
        self,
        has_status: Iterable[OrderStatus] = OK_STATUSES,
    ) -> float:
        return sum(
            map(
                lambda x: x[1].order_item.price_at_order_time,
                self.every_order_item(has_status=has_status),
            )
        )

    @computed_field
    @property
    def total_revenue_ok(self) -> float:
        return self.calculate_total_revenue(has_status=OK_STATUSES)

    @computed_field
    @property
    def total_revenue_done(self) -> float:
        return self.calculate_total_revenue(has_status=DONE_STATUSES)

    @computed_field
    @property
    def delivery_rate(self) -> float:
        total_count = self.total_order_count
        return self.order_count_done / total_count if total_count != 0 else 0

    @computed_field
    @property
    def cancellation_rate(self) -> float:
        total_count = self.total_order_count
        return self.order_count_cancelled / total_count if total_count != 0 else 0

    @computed_field
    @property
    def average_order_value(self) -> float:
        ok_count = self.order_count_ok
        return self.total_revenue_ok / ok_count if ok_count != 0 else 0

    @computed_field
    @property
    def most_ordered_items(self) -> list[ReportMenuItemSum]:
        materialized_items: list[ReportItem] = [
            item for _, item in self.every_order_item(has_status=DONE_STATUSES)
        ]

        menu_by_id = dict[Id, Menu]()
        menu_item_by_id = dict[Id, MenuItem]()

        items_by_id = dict[Id, set[ReportItem]]()

        for item in materialized_items:
            menu_by_id[item.menu.id] = item.menu
            menu_item_by_id[item.menu_item.id] = item.menu_item
            items_by_id.setdefault(item.menu_item.id, set()).add(item)

        item_summaries_by_id = dict[Id, ReportMenuItemSum]()

        for id, items in items_by_id.items():
            menu_item = menu_item_by_id[id]
            menu = menu_by_id[menu_item.menu_id]

            item_summaries_by_id[id] = ReportMenuItemSum(
                menu=menu,
                menu_item=menu_item,
                materialized_items=items,
            )

        # sort first by quantity, then tiebreak by name,
        # then finally sort by item id (chronological)
        return sorted(
            item_summaries_by_id.values(),
            key=lambda s: (s.total_quantity, s.name, s.menu_item.id),
            reverse=True,
        )

    def __str__(self) -> str:
        most_ordered_items = self.most_ordered_items
        lines = [
            f"-- {self.report_title} --",
            f"Total order count: {self.total_order_count}",
            f"Total revenue, in progress: {self.total_revenue_ok}",
            f"Total revenue, confirmed: {self.total_revenue_done}",
            f"Delivery rate: {self.delivery_rate * 100:.0f}%",
            f"Cancellation rate: {self.cancellation_rate * 100:.1f}%",
            f"Average order value: ${self.average_order_value:.2f}",
            f"Most ordered items ({len(most_ordered_items)}):",
            *map(lambda s: f"- {s}", most_ordered_items),
        ]
        return "\n".join(lines)


class RestaurantReport(BaseReport):
    range_start_at: datetime
    range_end_at: datetime

    restaurant: Restaurant

    materialized_orders: list[tuple[Order, frozenset[ReportItem]]] = Field(exclude=True)

    @computed_field
    @property
    @override
    def report_title(self) -> str:
        return self.restaurant.name

    @computed_field
    @property
    @override
    def total_order_count(self) -> int:
        return len(self.materialized_orders)

    @override
    def every_order(
        self,
        has_status: Iterable[OrderStatus] = OK_STATUSES,
    ) -> Iterable[tuple[Order, frozenset[ReportItem]]]:
        for order, items in self.materialized_orders:
            if order.status in has_status:
                yield order, items


class CompositeReport(BaseReport):
    restaurant_reports: list[RestaurantReport] = Field(exclude=True)

    @computed_field
    @property
    @override
    def report_title(self) -> str:
        return f"Composite report of {len(self.restaurant_reports)} restaurants"

    @computed_field
    @property
    @override
    def total_order_count(self) -> int:
        return sum(r.total_order_count for r in self.restaurant_reports)

    @override
    def every_order(
        self,
        has_status: Iterable[OrderStatus] = OK_STATUSES,
    ) -> Iterable[tuple[Order, frozenset[ReportItem]]]:
        for report in self.restaurant_reports:
            yield from report.every_order(has_status=has_status)


def _fix_datetime_tz(dt: datetime) -> datetime:
    return (
        dt.replace(tzinfo=UTC)
        if dt.tzinfo is None
        else dt.astimezone(UTC)
    )


def create_restaurant_report(
    restaurant_id: Id,
    range_start_at: datetime = datetime.min,
    range_end_at: datetime = datetime.max,
) -> RestaurantReport:
    range_start_at = _fix_datetime_tz(range_start_at)
    range_end_at = _fix_datetime_tz(range_end_at)

    selected_restaurant = restaurants.unique(id=restaurant_id)

    selected_menus = menus.select(restaurant_id=restaurant_id)
    selected_menu_items = menu_items.select(restaurant_id=restaurant_id)

    selected_orders = list(
        filter(
            lambda o: range_start_at <= _fix_datetime_tz(o.updated_at) <= range_end_at,
            orders.select(restaurant_id=restaurant_id),
        )
    )

    menu_by_id = {menu.id: menu for menu in selected_menus}
    menu_item_by_id = {item.id: item for item in selected_menu_items}

    materialized_orders = list(
        (
            order,
            frozenset(
                ReportItem(
                    order=order,
                    order_item=item,
                    menu=menu_by_id[item.menu_id],
                    menu_item=menu_item_by_id[item.menu_item_id],
                )
                for item in order.items.values()
            ),
        )
        for order in selected_orders
    )

    return RestaurantReport(
        range_start_at=range_start_at,
        range_end_at=range_end_at,
        restaurant=selected_restaurant,
        materialized_orders=materialized_orders,
    )


def create_composite_report(
    restaurant_ids: Iterable[Id],
    range_start_at: datetime = datetime.min,
    range_end_at: datetime = datetime.max,
) -> CompositeReport:
    restaurant_reports = [
        create_restaurant_report(restaurant_id, range_start_at, range_end_at)
        for restaurant_id in restaurant_ids
    ]
    return CompositeReport(restaurant_reports=restaurant_reports)
