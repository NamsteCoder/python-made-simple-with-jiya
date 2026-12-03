"""The shapes of the data that travel in and out of the API."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class StrictModel(BaseModel):
    """Base for everything a client sends: unknown fields are refused."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Credentials(StrictModel):
    email: str = Field(max_length=120)
    password: str = Field(min_length=8, max_length=100)

    @field_validator("email")
    @classmethod
    def email_looks_real(cls, value: str) -> str:
        value = value.lower()
        if value.count("@") != 1 or "." not in value.split("@")[1]:
            raise ValueError("this does not look like an email address")
        return value


class ProductCreate(StrictModel):
    name: str = Field(min_length=2, max_length=80)
    description: str = Field(default="", max_length=500)
    price_paise: int = Field(gt=0, le=100_000_000)
    stock: int = Field(ge=0, le=1_000_000)


class ProductUpdate(StrictModel):
    name: str | None = Field(default=None, min_length=2, max_length=80)
    description: str | None = Field(default=None, max_length=500)
    price_paise: int | None = Field(default=None, gt=0, le=100_000_000)
    stock: int | None = Field(default=None, ge=0, le=1_000_000)
    is_active: bool | None = None


class CartQuantity(StrictModel):
    quantity: int = Field(ge=1, le=20)


class StatusChange(StrictModel):
    status: Literal["shipped", "delivered", "cancelled"]


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserPublic(BaseModel):
    id: int
    email: str
    role: str


class Product(BaseModel):
    id: int
    name: str
    description: str
    price_paise: int
    stock: int
    is_active: bool


class ProductPage(BaseModel):
    items: list[Product]
    total: int


class CartLine(BaseModel):
    product_id: int
    name: str
    unit_price_paise: int
    quantity: int
    line_total_paise: int
    available: bool


class Cart(BaseModel):
    items: list[CartLine]
    total_paise: int


class OrderLine(BaseModel):
    product_id: int
    name: str
    unit_price_paise: int
    quantity: int
    line_total_paise: int


class Order(BaseModel):
    id: int
    status: str
    total_paise: int
    created_at: str
    items: list[OrderLine]
