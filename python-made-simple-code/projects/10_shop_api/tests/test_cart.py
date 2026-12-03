import pytest

from app import cart, catalog


def test_empty_cart(shop):
    assert cart.get_cart(shop["asha"]) == {"items": [], "total_paise": 0}


def test_cart_totals(shop):
    cart.set_item(shop["asha"], shop["book"], 2)
    cart.set_item(shop["asha"], shop["pack"], 3)
    result = cart.get_cart(shop["asha"])
    assert [(i["name"], i["quantity"], i["line_total_paise"]) for i in result["items"]] == [
        ("Book", 2, 99800), ("Sticker pack", 3, 29700),
    ]
    assert result["total_paise"] == 129500


def test_setting_an_item_again_replaces_the_quantity(shop):
    cart.set_item(shop["asha"], shop["book"], 2)
    cart.set_item(shop["asha"], shop["book"], 5)
    assert cart.get_cart(shop["asha"])["items"][0]["quantity"] == 5


def test_each_customer_has_a_separate_cart(shop):
    cart.set_item(shop["asha"], shop["book"], 1)
    assert cart.get_cart(shop["ravi"])["items"] == []


def test_unknown_or_withdrawn_product_cannot_be_added(shop):
    catalog.update_product(shop["book"], {"is_active": False})
    for product_id in (shop["book"], 999):
        with pytest.raises(cart.ProductUnavailableError):
            cart.set_item(shop["asha"], product_id, 1)


def test_cart_shows_when_stock_is_too_low(shop):
    cart.set_item(shop["asha"], shop["stand"], 5)
    assert cart.get_cart(shop["asha"])["items"][0]["available"] == 0


def test_remove_item(shop):
    cart.set_item(shop["asha"], shop["book"], 1)
    assert cart.remove_item(shop["asha"], shop["book"]) is True
    assert cart.remove_item(shop["asha"], shop["book"]) is False
