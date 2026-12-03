"""The shapes of the data that travel in and out of the API."""

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

Role = Literal["viewer", "hr", "admin"]


class StrictModel(BaseModel):
    """Base for everything a client sends: unknown fields are refused."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Credentials(StrictModel):
    username: str = Field(min_length=3, max_length=30)
    password: str = Field(min_length=8, max_length=100)


class UserCreate(Credentials):
    role: Role


class DepartmentCreate(StrictModel):
    name: str = Field(min_length=2, max_length=50)


class EmployeeCreate(StrictModel):
    name: str = Field(min_length=2, max_length=80)
    email: str = Field(max_length=120)
    job_title: str = Field(min_length=2, max_length=80)
    salary: int = Field(gt=0, le=10_000_000)
    department_id: int
    joined_on: date

    @field_validator("email")
    @classmethod
    def email_looks_real(cls, value: str) -> str:
        value = value.lower()
        if value.count("@") != 1 or "." not in value.split("@")[1]:
            raise ValueError("this does not look like an email address")
        return value


class EmployeeUpdate(StrictModel):
    name: str | None = Field(default=None, min_length=2, max_length=80)
    job_title: str | None = Field(default=None, min_length=2, max_length=80)
    department_id: int | None = None


class SalaryChange(StrictModel):
    new_salary: int = Field(gt=0, le=10_000_000)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserPublic(BaseModel):
    id: int
    username: str
    role: Role


class Department(BaseModel):
    id: int
    name: str
    headcount: int = 0


class EmployeePublic(BaseModel):
    """What every logged-in user may see. There is no salary here."""

    id: int
    name: str
    email: str
    job_title: str
    department: str
    joined_on: date
    is_active: bool


class EmployeePage(BaseModel):
    items: list[EmployeePublic]
    total: int


class SalaryRecord(BaseModel):
    old_salary: int
    new_salary: int
    changed_by: str
    changed_at: str


class SalaryView(BaseModel):
    """Salary details, for HR and administrators only."""

    employee_id: int
    name: str
    salary: int
    history: list[SalaryRecord]


class PayrollRow(BaseModel):
    department: str
    headcount: int
    total_salary: int
    average_salary: float
