"""
Rules:
  * Revenue counts DELIVERED orders only (cancelled and every other status excluded).
    Orders with no restaurant are grouped under "(no restaurant)".
  * Most-ordered items = total quantity across all delivered orders.
  * Tie-breaking (consistent everywhere): primary metric descending, then key
    ascending (string form of the ULID / status name).
  * Statuses are always all listed (zero when absent), in enum definition order.
  * Empty input yields a valid report with zeros / "(none)" lines.
"""
from __future__ import annotations

import tempfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

from ulid import ULID

from app.models import Order
from app.models.order import OrderStatus
from app.repositories import restaurants
from app.repositories import orders as orders_repo

NO_RESTAURANT = "(no restaurant)"


def revenue_by_restaurant(orders: list[Order]) -> list[tuple[str, float]]:
    """Delivered orders only. Sorted by revenue desc, then restaurant id asc."""
    totals: dict[str, float] = defaultdict(float)
    for o in orders:
        if o.status != OrderStatus.delivered:
            continue
        key = str(o.restaurant_id) if o.restaurant_id is not None else NO_RESTAURANT
        totals[key] += o.total_price
    return sorted(totals.items(), key=lambda kv: (-kv[1], kv[0]))


def most_ordered_items(orders: list[Order], top_n: int = 10) -> list[tuple[str, int]]:
    """Total quantity per menu item over delivered orders.
    Sorted by quantity desc, then item id asc; truncated to top_n."""
    counts: Counter[str] = Counter()
    for o in orders:
        if o.status != OrderStatus.delivered:
            continue
        for item in o.items.values():
            counts[str(item.menu_item_id)] += getattr(item, "quantity", 1)
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:top_n]


def order_counts_by_status(orders: list[Order]) -> list[tuple[str, int]]:
    """Every OrderStatus member is listed (zero if none), in enum order."""
    from_orders = Counter(str(o.status) for o in orders)
    names = [str(s) for s in OrderStatus]

    return [(n, from_orders.get(n, 0)) for n in names]


def generate_report_by_owner_id(
    owner_id: ULID,
    output_dir: str | Path | None = None,
    top_n: int = 10,
) -> str:
    """Build a single .txt report, save it locally, and return its path."""
    orders = []
    owner_restaurants = restaurants.select(owner_id=owner_id)

    for restaurant in owner_restaurants:
        id = restaurant.id
        restaurant_orders = orders_repo.select(restaurant_id=id)
        orders += restaurant_orders

    revenue = revenue_by_restaurant(orders)
    items = most_ordered_items(orders, top_n)
    statuses = order_counts_by_status(orders)

    lines = [
        "ORDER REPORT",
        f"Generated: {datetime.now(timezone.utc).isoformat(timespec='seconds')}",
        f"Orders analysed: {len(orders)}",
        "",
        "REVENUE BY RESTAURANT (delivered orders only)",
    ]
    lines += [f"  {rid}: {amt}" for rid, amt in revenue] or ["  (none)"]
    lines.append(f"  TOTAL: {sum((a for _, a in revenue), float('0.00'))}")

    lines += ["", f"MOST-ORDERED MENU ITEMS (top {top_n}, excludes cancelled)"]
    lines += [f"  {i}. {mid}: {qty}" for i, (mid, qty) in enumerate(items, 1)] or ["  (none)"]

    lines += ["", "ORDER COUNTS BY STATUS"]
    lines += [f"  {name}: {n}" for name, n in statuses]
    lines += ["", "Ties: ordered by metric descending, then key ascending."]

    out_dir = Path(output_dir) if output_dir else Path(tempfile.gettempdir())
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = out_dir / f"order_report_{stamp}.txt"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(path)
