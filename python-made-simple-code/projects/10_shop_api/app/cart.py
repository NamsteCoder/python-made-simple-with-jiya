"""The shopping cart: one row per user and product."""

from contextlib import closing

from .database import get_connection


class ProductUnavailableError(Exception):
    """The product does not exist or is no longer sold."""


def set_item(user_id, product_id, quantity):
    """Put a product in the cart with this quantity, replacing any old quantity."""
    with closing(get_connection()) as connection, connection:
        product = connection.execute(
            "SELECT id FROM products WHERE id = ? AND is_active = 1", (product_id,)
        ).fetchone()
        if product is None:
            raise ProductUnavailableError(f"Product {product_id} is not available")
        connection.execute(
            """
            INSERT INTO cart_items (user_id, product_id, quantity) VALUES (?, ?, ?)
            ON CONFLICT (user_id, product_id) DO UPDATE SET quantity = excluded.quantity
            """,
            (user_id, product_id, quantity),
        )


def remove_item(user_id, product_id):
    """Take a product out of the cart. Return True if it was there."""
    with closing(get_connection()) as connection, connection:
        cursor = connection.execute(
            "DELETE FROM cart_items WHERE user_id = ? AND product_id = ?", (user_id, product_id)
        )
        return cursor.rowcount == 1


def get_cart(user_id):
    """Return the cart with today's prices and its total."""
    with closing(get_connection()) as connection:
        rows = connection.execute(
            """
            SELECT p.id AS product_id, p.name, p.price_paise AS unit_price_paise,
                   c.quantity, p.price_paise * c.quantity AS line_total_paise,
                   (p.is_active = 1 AND p.stock >= c.quantity) AS available
            FROM cart_items AS c
            JOIN products AS p ON p.id = c.product_id
            WHERE c.user_id = ?
            ORDER BY p.name
            """,
            (user_id,),
        ).fetchall()
    items = [dict(row) for row in rows]
    return {"items": items, "total_paise": sum(item["line_total_paise"] for item in items)}
