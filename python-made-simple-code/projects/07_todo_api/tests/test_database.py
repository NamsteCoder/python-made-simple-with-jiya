from app import database as db


def add_samples():
    db.create_task("Buy milk", priority=1, due_date="2026-12-01")
    db.create_task("Pay electricity bill", notes="before the 10th", priority=3, due_date="2026-12-10")
    db.create_task("Call the plumber")
    db.create_task("Book train tickets", priority=3)


def test_new_task_has_defaults():
    task = db.get_task(db.create_task("Buy milk"))
    assert task["title"] == "Buy milk"
    assert (task["notes"], task["priority"], task["due_date"], task["done"]) == ("", 2, None, 0)


def test_missing_task_is_none():
    assert db.get_task(99) is None


def test_list_returns_page_and_total():
    add_samples()
    items, total = db.list_tasks(limit=2, offset=0)
    assert [task["id"] for task in items] == [1, 2]
    assert total == 4
    items, total = db.list_tasks(limit=2, offset=2)
    assert [task["id"] for task in items] == [3, 4]


def test_filters_combine():
    add_samples()
    db.update_task(4, {"done": 1})
    items, total = db.list_tasks(done=False, priority=3)
    assert [task["title"] for task in items] == ["Pay electricity bill"]
    assert total == 1


def test_search_looks_in_title_and_notes():
    add_samples()
    assert [t["id"] for t in db.list_tasks(search="bill")[0]] == [2]
    assert [t["id"] for t in db.list_tasks(search="10th")[0]] == [2]
    assert db.list_tasks(search="zebra") == ([], 0)


def test_sort_by_due_date_puts_undated_tasks_last():
    add_samples()
    assert [t["id"] for t in db.list_tasks(sort="due")[0]] == [1, 2, 3, 4]


def test_sort_by_priority_puts_urgent_first():
    add_samples()
    assert [t["id"] for t in db.list_tasks(sort="priority")[0]] == [2, 4, 3, 1]


def test_update_changes_only_the_given_fields():
    task_id = db.create_task("Buy milk", notes="2 litres")
    assert db.update_task(task_id, {"done": 1, "title": "Buy milk and bread"})
    task = db.get_task(task_id)
    assert (task["title"], task["notes"], task["done"]) == ("Buy milk and bread", "2 litres", 1)


def test_update_ignores_columns_that_are_not_allowed():
    task_id = db.create_task("Buy milk")
    db.update_task(task_id, {"id": 500, "created_at": "never", "title": "Changed"})
    task = db.get_task(task_id)
    assert task["id"] == task_id and task["title"] == "Changed"


def test_update_and_delete_report_missing_tasks():
    assert db.update_task(99, {"done": 1}) is False
    assert db.delete_task(99) is False


def test_delete_removes_the_task():
    task_id = db.create_task("Buy milk")
    assert db.delete_task(task_id) is True
    assert db.get_task(task_id) is None


def test_statistics_count_overdue_unfinished_tasks():
    add_samples()
    db.update_task(4, {"done": 1})
    assert db.statistics("2026-12-05") == {"total": 4, "done": 1, "pending": 3, "overdue": 1}
    assert db.statistics("2026-12-20")["overdue"] == 2


def test_statistics_of_empty_table_are_zero():
    assert db.statistics("2026-12-05") == {"total": 0, "done": 0, "pending": 0, "overdue": 0}


def test_search_text_is_treated_as_data_not_sql():
    add_samples()
    items, total = db.list_tasks(search="'; DROP TABLE tasks; --")
    assert (items, total) == ([], 0)
    assert db.list_tasks()[1] == 4
