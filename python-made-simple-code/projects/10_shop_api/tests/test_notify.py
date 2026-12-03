import asyncio
import time

from app import notify

ORDER = {"id": 7, "total_paise": 229700, "items": [{"quantity": 2}, {"quantity": 1}]}


def test_rupees():
    assert notify.rupees(229700) == "Rs. 2,297.00"
    assert notify.rupees(9905) == "Rs. 99.05"


def test_both_messages_are_sent_at_the_same_time():
    start = time.perf_counter()
    sent = asyncio.run(notify.announce_order("asha@example.com", ORDER))
    assert sent == [
        "Email to asha@example.com: order 7 confirmed, Rs. 2,297.00",
        "Warehouse: pack order 7, 3 units",
    ]
    assert time.perf_counter() - start < 0.9      # two waits of 0.5 s, side by side


def test_one_failure_does_not_stop_the_other():
    async def broken():
        raise ConnectionError("mail server down")

    sent = asyncio.run(notify.announce_order("a@example.com", ORDER, [broken(), notify.tell_warehouse(ORDER)]))
    assert sent == ["Warehouse: pack order 7, 3 units"]


def test_a_slow_sender_is_abandoned(monkeypatch):
    async def slow():
        await asyncio.sleep(5)

    monkeypatch.setattr(notify, "TIMEOUT_SECONDS", 0.1)
    assert asyncio.run(notify.announce_order("a@example.com", ORDER, [slow()])) == []
