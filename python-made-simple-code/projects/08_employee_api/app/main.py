"""Employee Management Backend. Start it with:  fastapi dev app/main.py"""

import logging

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from . import database, security
from .schemas import (
    Credentials,
    Department,
    DepartmentCreate,
    EmployeeCreate,
    EmployeePage,
    EmployeePublic,
    EmployeeUpdate,
    PayrollRow,
    SalaryChange,
    SalaryView,
    Token,
    UserCreate,
    UserPublic,
)

logger = logging.getLogger(__name__)
app = FastAPI(title="Employee Management API", version="1.0.0")
database.create_tables()
bearer = HTTPBearer()


# ----- who is calling, and what may they do? -----

def current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer)) -> dict:
    """Return the logged-in user, or stop with 401."""
    username = security.verify_token(credentials.credentials)
    user = database.get_user(username) if username else None
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return user


def require_role(minimum: str):
    """Build a dependency that admits only users of at least this role."""

    def checker(user: dict = Depends(current_user)) -> dict:
        if not security.role_allows(user["role"], minimum):
            logger.warning("%s (%s) was refused: needs %s", user["username"], user["role"], minimum)
            raise HTTPException(status_code=403, detail=f"This needs the '{minimum}' role")
        return user

    return checker


def employee_or_404(employee_id: int) -> dict:
    employee = database.get_employee(employee_id)
    if employee is None:
        raise HTTPException(status_code=404, detail=f"Employee {employee_id} not found")
    return employee


# ----- login and users -----

@app.post("/auth/login")
def login(credentials: Credentials) -> Token:
    user = database.get_user(credentials.username)
    if user is None or not security.verify_password(credentials.password, user["password_hash"]):
        logger.warning("Failed login for %r", credentials.username)
        raise HTTPException(status_code=401, detail="Wrong username or password")
    return Token(access_token=security.create_token(user["username"]))


@app.get("/me")
def read_me(user: dict = Depends(current_user)) -> UserPublic:
    return user


@app.post("/users", status_code=201)
def create_user(new_user: UserCreate, admin: dict = Depends(require_role("admin"))) -> UserPublic:
    try:
        database.create_user(
            new_user.username, security.hash_password(new_user.password), new_user.role
        )
    except database.DuplicateError:
        raise HTTPException(status_code=409, detail="That username is taken") from None
    logger.info("%s created user %s (%s)", admin["username"], new_user.username, new_user.role)
    return database.get_user(new_user.username)


# ----- departments -----

@app.get("/departments")
def read_departments(user: dict = Depends(current_user)) -> list[Department]:
    return database.list_departments()


@app.post("/departments", status_code=201)
def create_department(
    department: DepartmentCreate, admin: dict = Depends(require_role("admin"))
) -> Department:
    try:
        department_id = database.create_department(department.name)
    except database.DuplicateError:
        raise HTTPException(status_code=409, detail="That department exists") from None
    return {"id": department_id, "name": department.name, "headcount": 0}


# ----- employees -----

@app.get("/employees")
def read_employees(
    department_id: int | None = None,
    search: str | None = Query(default=None, max_length=50),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    user: dict = Depends(current_user),
) -> EmployeePage:
    items, total = database.list_employees(department_id, search, False, limit, offset)
    return {"items": items, "total": total}


@app.get("/employees/{employee_id}")
def read_employee(employee_id: int, user: dict = Depends(current_user)) -> EmployeePublic:
    return employee_or_404(employee_id)


@app.post("/employees", status_code=201)
def create_employee(
    employee: EmployeeCreate, user: dict = Depends(require_role("hr"))
) -> EmployeePublic:
    try:
        employee_id = database.create_employee(
            employee.name,
            employee.email,
            employee.job_title,
            employee.salary,
            employee.department_id,
            employee.joined_on.isoformat(),
        )
    except database.DuplicateError:
        raise HTTPException(status_code=409, detail="That email is already used") from None
    except database.UnknownDepartmentError:
        raise HTTPException(status_code=422, detail="No such department") from None
    logger.info("%s created employee %s", user["username"], employee_id)
    return database.get_employee(employee_id)


@app.patch("/employees/{employee_id}")
def update_employee(
    employee_id: int, changes: EmployeeUpdate, user: dict = Depends(require_role("hr"))
) -> EmployeePublic:
    values = {key: value for key, value in changes.model_dump(exclude_unset=True).items()
              if value is not None}
    try:
        found = database.update_employee(employee_id, values)
    except database.UnknownDepartmentError:
        raise HTTPException(status_code=422, detail="No such department") from None
    if not found:
        raise HTTPException(status_code=404, detail=f"Employee {employee_id} not found")
    return database.get_employee(employee_id)


@app.delete("/employees/{employee_id}", status_code=204)
def remove_employee(employee_id: int, admin: dict = Depends(require_role("admin"))) -> None:
    if not database.deactivate_employee(employee_id):
        raise HTTPException(status_code=404, detail=f"Employee {employee_id} not found")
    logger.info("%s deactivated employee %s", admin["username"], employee_id)


# ----- salaries: HR and administrators only -----

@app.get("/employees/{employee_id}/salary")
def read_salary(employee_id: int, user: dict = Depends(require_role("hr"))) -> SalaryView:
    employee = employee_or_404(employee_id)
    return {
        "employee_id": employee["id"],
        "name": employee["name"],
        "salary": employee["salary"],
        "history": database.salary_history(employee_id),
    }


@app.put("/employees/{employee_id}/salary")
def change_salary(
    employee_id: int, change: SalaryChange, user: dict = Depends(require_role("hr"))
) -> SalaryView:
    old_salary = database.change_salary(employee_id, change.new_salary, user["username"])
    if old_salary is None:
        raise HTTPException(status_code=404, detail=f"Employee {employee_id} not found")
    logger.info("%s changed the salary of employee %s", user["username"], employee_id)
    return read_salary(employee_id, user)


@app.get("/reports/payroll")
def payroll_report(user: dict = Depends(require_role("hr"))) -> list[PayrollRow]:
    return database.payroll_summary()
