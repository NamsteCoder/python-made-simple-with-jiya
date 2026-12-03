"""Orders: checkout, history, status changes and cancellation."""

from contextlib import closing

from .database import get_connection

# From each status, the statuses an administrator may move an order to.
NEXT_STATUS = {
    "placed": {"shipped", "cancelled"},
    "shipped": {"delivered"},
    "delivered": set(),
    "cancelled": set(),
}


class EmptyCartError(Exception):
    """Checkout was asked for an empty cart."""


class OutOfStockError(Exception):
    """A product in the cart cannot be supplied in the quantity wanted."""


class StatusError(Exception):
    """The order cannot move to the status asked for."""


def checkout(user_id):
    """Turn the user's cart into an order. All of it happens, or none of it.

    Return the new order's id.
    """
    with closing(get_connection()) as connection, connection:
        cart = connection.execute(
            """
            SELECT p.id, p.name, p.price_paise, c.quantity
            FROM cart_items AS c
            JOIN products AS p ON p.id = c.product_id
            WHERE c.user_id = ?
            ORDER BY p.name
            """,
            (user_id,),
        ).fetchall()
        if not cart:
            raise EmptyCartError("Your cart is empty")

        for item in cart:
            cursor = connection.execute(
                """
                UPDATE products SET stock = stock - ?
                WHERE id = ? AND is_active = 1 AND stock >= ?
                """,
                (item["quantity"], item["id"], item["quantity"]),
            )
            if cursor.rowcount == 0:
                raise OutOfStockError(f"Not enough stock for '{item['name']}'")

        total = sum(item["price_paise"] * item["quantity"] for item in cart)
        order_id = connection.execute(
            "INSERT INTO orders (user_id, total_paise) VALUES (?, ?)", (user_id, total)
        ).lastrowid
        connection.executemany(
            """
            INSERT INTO order_items (order_id, product_id, name, unit_price_paise, quantity)
            VALUES (?, ?, ?, ?, ?)
            """,
            [(order_id, item["id"], item["name"], item["price_paise"], item["quantity"])
             for item in cart],
        )
        connection.execute("DELETE FROM cart_items WHERE user_id = ?", (user_id,))
        return order_id


def _with_items(connection, order_row):
    order = dict(order_row)
    rows = connection.execute(
        """
        SELECT product_id, name, unit_price_paise, quantity,
               unit_price_paise * quantity AS line_total_paise
        FROM order_items WHERE order_id = ? ORDER BY name
        """,
        (order["id"],),
    ).fetchall()
    order["items"] = [dict(row) for row in rows]
    return order


def get_order(order_id):
    with closing(get_connection()) as connection:
        row = connection.execute(
            "SELECT id, user_id, status, total_paise, created_at FROM orders WHERE id = ?",
            (order_id,),
        ).fetchone()
        return _with_items(connection, row) if row else None


def list_orders(user_id=None):
    """Return orders, newest first. With a user_id, only that user's orders."""
    query = "SELECT id, user_id, status, total_paise, created_at FROM orders"
    values = []
    if user_id is not None:
        query += " WHERE user_id = ?"
        values.append(user_id)
    with closing(get_connection()) as connection:
        rows = connection.execute(query + " ORDER BY id DESC", values).fetchall()
        return [_with_items(connection, row) for row in rows]


def change_status(order_id, new_status):
    """Move an order to a new status. Cancelling puts the stock back.

    Return False if there is no such order.
    """
    with closing(get_connection()) as connection, connection:
        row = connection.execute(
            "SELECT status FROM orders WHERE id = ?", (order_id,)
        ).fetchone()
        if row is None:
            return False
        if new_status not in NEXT_STATUS[row["status"]]:
            raise StatusError(f"An order that is '{row['status']}' cannot become '{new_status}'")
        if new_status == "cancelled":
            connection.execute(
                """
                UPDATE products
                SET stock = stock + (SELECT quantity FROM order_items
                                     WHERE order_id = ? AND product_id = products.id)
                WHERE id IN (SELECT product_id FROM order_items WHERE order_id = ?)
                """,
                (order_id, order_id),
            )
        connection.execute("UPDATE orders SET status = ? WHERE id = ?", (new_status, order_id))
        return True
