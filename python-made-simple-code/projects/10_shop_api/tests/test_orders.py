import pytest

from app import cart, catalog, orders


def stock(product_id):
    return catalog.get_product(product_id)["stock"]


def test_checkout_creates_the_order_reduces_stock_and_empties_the_cart(shop):
    cart.set_item(shop["asha"], shop["book"], 2)
    cart.set_item(shop["asha"], shop["stand"], 1)
    order = orders.get_order(orders.checkout(shop["asha"]))
    assert (order["status"], order["total_paise"]) == ("placed", 229700)
    assert [(i["name"], i["quantity"]) for i in order["items"]] == [("Book", 2), ("Laptop stand", 1)]
    assert (stock(shop["book"]), stock(shop["stand"])) == (8, 2)
    assert cart.get_cart(shop["asha"])["items"] == []


def test_empty_cart_cannot_be_checked_out(shop):
    with pytest.raises(orders.EmptyCartError):
        orders.checkout(shop["asha"])


def test_failed_checkout_changes_nothing_at_all(shop):
    cart.set_item(shop["asha"], shop["book"], 2)
    cart.set_item(shop["asha"], shop["stand"], 5)       # only 3 in stock
    with pytest.raises(orders.OutOfStockError, match="Laptop stand"):
        orders.checkout(shop["asha"])
    assert (stock(shop["book"]), stock(shop["stand"])) == (10, 3)
    assert orders.list_orders() == []
    assert len(cart.get_cart(shop["asha"])["items"]) == 2


def test_the_last_units_cannot_be_sold_twice(shop):
    cart.set_item(shop["asha"], shop["stand"], 2)
    cart.set_item(shop["ravi"], shop["stand"], 2)
    orders.checkout(shop["asha"])
    with pytest.raises(orders.OutOfStockError):
        orders.checkout(shop["ravi"])
    assert stock(shop["stand"]) == 1


def test_an_order_keeps_the_price_that_was_paid(shop):
    cart.set_item(shop["asha"], shop["book"], 1)
    order_id = orders.checkout(shop["asha"])
    catalog.update_product(shop["book"], {"price_paise": 99900, "name": "Book, 2nd edition"})
    order = orders.get_order(order_id)
    assert order["total_paise"] == 49900
    assert (order["items"][0]["name"], order["items"][0]["unit_price_paise"]) == ("Book", 49900)


def test_customers_see_only_their_own_orders(shop):
    cart.set_item(shop["asha"], shop["book"], 1)
    orders.checkout(shop["asha"])
    assert len(orders.list_orders(shop["asha"])) == 1
    assert orders.list_orders(shop["ravi"]) == []
    assert len(orders.list_orders()) == 1


def test_cancelling_puts_the_stock_back(shop):
    cart.set_item(shop["asha"], shop["book"], 2)
    cart.set_item(shop["asha"], shop["pack"], 10)
    order_id = orders.checkout(shop["asha"])
    assert orders.change_status(order_id, "cancelled") is True
    assert (stock(shop["book"]), stock(shop["pack"]), stock(shop["stand"])) == (10, 100, 3)
    assert orders.get_order(order_id)["status"] == "cancelled"


def test_status_can_only_move_forward(shop):
    cart.set_item(shop["asha"], shop["book"], 1)
    order_id = orders.checkout(shop["asha"])
    with pytest.raises(orders.StatusError, match="'placed' cannot become 'delivered'"):
        orders.change_status(order_id, "delivered")
    orders.change_status(order_id, "shipped")
    with pytest.raises(orders.StatusError):
        orders.change_status(order_id, "cancelled")
    orders.change_status(order_id, "delivered")
    assert stock(shop["book"]) == 9


def test_changing_a_missing_order(shop):
    assert orders.change_status(999, "shipped") is False
