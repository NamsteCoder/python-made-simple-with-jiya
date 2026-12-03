import pytest

from app import catalog, database


def test_products_are_listed_by_name_with_a_total(shop):
    items, total = catalog.list_products()
    assert [item["name"] for item in items] == ["Book", "Laptop stand", "Sticker pack"]
    assert total == 3


def test_search_looks_in_name_and_description(shop):
    assert [p["name"] for p in catalog.list_products(search="stick")[0]] == ["Sticker pack"]
    assert [p["name"] for p in catalog.list_products(search="folds")[0]] == ["Laptop stand"]


def test_paging(shop):
    items, total = catalog.list_products(limit=2, offset=2)
    assert [item["name"] for item in items] == ["Sticker pack"] and total == 3


def test_withdrawn_and_sold_out_products(shop):
    catalog.update_product(shop["book"], {"is_active": False})
    catalog.update_product(shop["stand"], {"stock": 0})
    assert catalog.list_products()[1] == 2
    assert [p["name"] for p in catalog.list_products(in_stock_only=True)[0]] == ["Sticker pack"]


def test_update_ignores_columns_that_are_not_allowed(shop):
    assert catalog.update_product(shop["book"], {"id": 99, "price_paise": 39900}) is True
    assert catalog.get_product(shop["book"])["price_paise"] == 39900
    assert catalog.update_product(999, {"price_paise": 1}) is False


def test_duplicate_names_and_emails_are_refused(shop):
    with pytest.raises(database.DuplicateError):
        catalog.create_product("Book", "", 100, 1)
    with pytest.raises(database.DuplicateError):
        database.create_user("asha@example.com", "hash")
