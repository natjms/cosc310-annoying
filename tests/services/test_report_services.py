from app.services.report import create_composite_report, create_restaurant_report
from tests.conftest import AllDressed


def test_restaurant_report(all_dressed: AllDressed):
    first_restaurant_id = next(iter(all_dressed.restaurants.keys()))
    assert (
        str(create_restaurant_report(first_restaurant_id))
        == """-- Trattoria Bellini --
Total order count: 7
Total revenue, in progress: 246.0
Total revenue, confirmed: 140.0
Delivery rate: 43%
Cancellation rate: 14.3%
Average order value: $41.00
Most ordered items (4):
- Handmade Pasta > Truffle Mushroom Tagliatelle     \tx3\t$58.50
- Handmade Pasta > Spicy Vodka Rigatoni             \tx3\t$48.00
- Wood-Fired Pizzas > Prosciutto & Arugula Pie      \tx1\t$18.50
- Wood-Fired Pizzas > Margherita Di Bufala          \tx1\t$15.00"""
    )


def test_composite_report(all_dressed: AllDressed):
    all_restaurant_ids = list(all_dressed.restaurants.keys())
    assert (
        str(create_composite_report(all_restaurant_ids))
        == """-- Composite report of 4 restaurants --
Total order count: 20
Total revenue, in progress: 540.75
Total revenue, confirmed: 304.75
Delivery rate: 50%
Cancellation rate: 15.0%
Average order value: $31.81
Most ordered items (12):
- Small Plates > Pan-Seared Pork Gyoza              \tx3\t$25.50
- Signature Drinks > Iced Ceremonial Matcha Latte   \tx3\t$20.25
- Morning Pastries > Almond Croissant               \tx3\t$18.75
- Handmade Pasta > Truffle Mushroom Tagliatelle     \tx3\t$58.50
- Handmade Pasta > Spicy Vodka Rigatoni             \tx3\t$48.00
- Ramen & Rice Bowls > Black Garlic Tonkotsu Ramen  \tx2\t$34.00
- Morning Pastries > Cardamom Morning Bun           \tx2\t$11.00
- Artisan Sandwiches > Roasted Squash Melt          \tx2\t$25.00
- Wood-Fired Pizzas > Prosciutto & Arugula Pie      \tx1\t$18.50
- Wood-Fired Pizzas > Margherita Di Bufala          \tx1\t$15.00
- Ramen & Rice Bowls > Crispy Katsu Curry Bowl      \tx1\t$16.50
- Artisan Sandwiches > Smoked Turkey Focaccia       \tx1\t$13.75"""
    )
