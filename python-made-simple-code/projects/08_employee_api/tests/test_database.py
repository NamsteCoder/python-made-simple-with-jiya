import pytest

from app import database as db


@pytest.fixture
def company():
    """Two departments and three employees."""
    tech = db.create_department("Technology")
    sales = db.create_department("Sales")
    db.create_department("Legal")
    db.create_employee("Asha Rao", "asha@example.com", "Developer", 90000, tech, "2024-06-01")
    db.create_employee("Ravi Menon", "ravi@example.com", "Tester", 70000, tech, "2025-01-15")
    db.create_employee("Meera Nair", "meera@example.com", "Sales Lead", 80000, sales, "2023-03-10")
    return {"tech": tech, "sales": sales}


def test_employee_comes_back_with_its_department_name(company):
    employee = db.get_employee(1)
    assert (employee["name"], employee["department"], employee["salary"]) == (
        "Asha Rao", "Technology", 90000,
    )


def test_duplicate_email_and_department_are_refused(company):
    with pytest.raises(db.DuplicateError):
        db.create_employee("Another Asha", "asha@example.com", "Developer", 1, company["tech"], "2026-01-01")
    with pytest.raises(db.DuplicateError):
        db.create_department("Sales")


def test_employee_needs_a_real_department(company):
    with pytest.raises(db.UnknownDepartmentError):
        db.create_employee("Zoya Khan", "zoya@example.com", "Analyst", 60000, 99, "2026-01-01")
    with pytest.raises(db.UnknownDepartmentError):
        db.update_employee(1, {"department_id": 99})


def test_list_filters_by_department_and_search(company):
    items, total = db.list_employees(department_id=company["tech"])
    assert [e["name"] for e in items] == ["Asha Rao", "Ravi Menon"] and total == 2
    assert [e["name"] for e in db.list_employees(search="lead")[0]] == ["Meera Nair"]


def test_deactivated_employee_is_hidden_but_not_deleted(company):
    assert db.deactivate_employee(2) is True
    assert db.deactivate_employee(2) is False
    assert [e["name"] for e in db.list_employees()[0]] == ["Asha Rao", "Meera Nair"]
    assert db.list_employees(include_inactive=True)[1] == 3
    assert db.get_employee(2)["is_active"] == 0


def test_salary_change_updates_and_records_history(company):
    assert db.change_salary(1, 99000, "meera") == 90000
    assert db.get_employee(1)["salary"] == 99000
    history = db.salary_history(1)
    assert len(history) == 1
    assert (history[0]["old_salary"], history[0]["new_salary"], history[0]["changed_by"]) == (
        90000, 99000, "meera",
    )


def test_failed_salary_change_leaves_no_trace(company):
    with pytest.raises(Exception):
        db.change_salary(1, -5, "meera")
    assert db.get_employee(1)["salary"] == 90000
    assert db.salary_history(1) == []


def test_salary_change_for_missing_or_inactive_employee(company):
    db.deactivate_employee(2)
    assert db.change_salary(2, 75000, "meera") is None
    assert db.change_salary(99, 75000, "meera") is None


def test_update_cannot_touch_salary_or_id(company):
    db.update_employee(1, {"salary": 1, "id": 50, "job_title": "Senior Developer"})
    employee = db.get_employee(1)
    assert (employee["salary"], employee["id"], employee["job_title"]) == (
        90000, 1, "Senior Developer",
    )


def test_departments_report_active_headcount(company):
    db.deactivate_employee(2)
    assert [(d["name"], d["headcount"]) for d in db.list_departments()] == [
        ("Legal", 0), ("Sales", 1), ("Technology", 1),
    ]


def test_payroll_summary(company):
    assert db.payroll_summary() == [
        {"department": "Technology", "headcount": 2, "total_salary": 160000, "average_salary": 80000.0},
        {"department": "Sales", "headcount": 1, "total_salary": 80000, "average_salary": 80000.0},
        {"department": "Legal", "headcount": 0, "total_salary": 0, "average_salary": 0},
    ]


def test_users_are_unique_and_roles_are_checked():
    db.create_user("asha", "hash", "hr")
    with pytest.raises(db.DuplicateError):
        db.create_user("asha", "hash", "viewer")
    with pytest.raises(Exception):
        db.create_user("ravi", "hash", "superuser")
    assert db.get_user("asha")["role"] == "hr"
    assert db.get_user("nobody") is None
