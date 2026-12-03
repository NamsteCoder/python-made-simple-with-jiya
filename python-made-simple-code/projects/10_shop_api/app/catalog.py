"""Products: what the shop sells."""

import sqlite3
from contextlib import closing

from .database import DuplicateError, get_connection

PRODUCT_COLUMNS = ("name", "description", "price_paise", "stock", "is_active")
SELECT = "SELECT id, name, description, price_paise, stock, is_active FROM products"


def create_product(name, description, price_paise, stock):
    try:
        with closing(get_connection()) as connection, connection:
            return connection.execute(
                "INSERT INTO products (name, description, price_paise, stock) VALUES (?, ?, ?, ?)",
                (name, description, price_paise, stock),
            ).lastrowid
    except sqlite3.IntegrityError:
        raise DuplicateError("A product with that name exists") from None


def get_product(product_id):
    with closing(get_connection()) as connection:
        row = connection.execute(SELECT + " WHERE id = ?", (product_id,)).fetchone()
    return dict(row) if row else None


def list_products(search=None, in_stock_only=False, limit=20, offset=0):
    """Return (active products on this page, total that match)."""
    conditions, values = ["is_active = 1"], []
    if search:
        conditions.append("(name LIKE ? OR description LIKE ?)")
        values.extend([f"%{search}%", f"%{search}%"])
    if in_stock_only:
        conditions.append("stock > 0")
    where = " WHERE " + " AND ".join(conditions)
    with closing(get_connection()) as connection:
        total = connection.execute("SELECT COUNT(*) FROM products" + where, values).fetchone()[0]
        rows = connection.execute(
            SELECT + where + " ORDER BY name LIMIT ? OFFSET ?", values + [limit, offset]
        ).fetchall()
    return [dict(row) for row in rows], total


def update_product(product_id, changes):
    """Change the allowed columns. Return True if the product exists."""
    columns = [column for column in changes if column in PRODUCT_COLUMNS]
    if not columns:
        return get_product(product_id) is not None
    assignments = ", ".join(f"{column} = ?" for column in columns)
    try:
        with closing(get_connection()) as connection, connection:
            cursor = connection.execute(
                f"UPDATE products SET {assignments} WHERE id = ?",
                [changes[column] for column in columns] + [product_id],
            )
            return cursor.rowcount == 1
    except sqlite3.IntegrityError:
        raise DuplicateError("A product with that name exists") from None
