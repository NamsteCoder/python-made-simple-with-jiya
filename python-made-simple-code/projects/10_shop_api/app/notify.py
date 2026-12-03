"""Messages sent after an order is placed. They run together (Chapter 67)."""

import asyncio
import logging

logger = logging.getLogger(__name__)
TIMEOUT_SECONDS = 5


def rupees(paise: int) -> str:
    """Format an amount held in paise, such as 129900, as 'Rs. 1,299.00'."""
    return f"Rs. {paise // 100:,}.{paise % 100:02d}"


async def email_customer(email: str, order: dict) -> str:
    # A real shop would call its email service here.
    await asyncio.sleep(0.5)
    return f"Email to {email}: order {order['id']} confirmed, {rupees(order['total_paise'])}"


async def tell_warehouse(order: dict) -> str:
    # A real shop would call the warehouse system here.
    await asyncio.sleep(0.5)
    units = sum(item["quantity"] for item in order["items"])
    return f"Warehouse: pack order {order['id']}, {units} units"


async def _within_time(sender):
    async with asyncio.timeout(TIMEOUT_SECONDS):
        return await sender


async def announce_order(email: str, order: dict, senders=None) -> list[str]:
    """Send every message at the same time. One failure never stops the others."""
    if senders is None:
        senders = [email_customer(email, order), tell_warehouse(order)]
    results = await asyncio.gather(
        *(_within_time(sender) for sender in senders),
        return_exceptions=True,
    )
    sent: list[str] = []
    for result in results:
        if isinstance(result, BaseException):
            logger.error("Order %s: a notification failed: %r", order["id"], result)
        else:
            logger.info(result)
            sent.append(result)
    return sent
