"""E-commerce Backend. Start it with:  fastapi dev app/main.py"""

import logging

from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException, Query
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from . import cart, catalog, database, notify, orders, security
from .schemas import (
    Cart,
    CartQuantity,
    Credentials,
    Order,
    Product,
    ProductCreate,
    ProductPage,
    ProductUpdate,
    StatusChange,
    Token,
    UserPublic,
)

logger = logging.getLogger(__name__)
app = FastAPI(title="Shop API", version="1.0.0")
database.create_tables()
bearer = HTTPBearer()


# ----- who is calling? -----

def current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer)) -> dict:
    user_id = security.verify_token(credentials.credentials)
    user = database.get_user(user_id=user_id) if user_id is not None else None
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return user


def admin_user(user: dict = Depends(current_user)) -> dict:
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Administrators only")
    return user


def own_order_or_404(order_id: int, user: dict) -> dict:
    """Return the order if this user may see it. Otherwise 404, never 403."""
    order = orders.get_order(order_id)
    if order is None or (order["user_id"] != user["id"] and user["role"] != "admin"):
        raise HTTPException(status_code=404, detail=f"Order {order_id} not found")
    return order


# ----- accounts -----

@app.post("/auth/register", status_code=201)
def register(credentials: Credentials) -> UserPublic:
    try:
        user_id = database.create_user(
            credentials.email, security.hash_password(credentials.password)
        )
    except database.DuplicateError as error:
        raise HTTPException(status_code=409, detail=str(error)) from None
    return database.get_user(user_id=user_id)


@app.post("/auth/login")
def login(credentials: Credentials) -> Token:
    user = database.get_user(email=credentials.email)
    if user is None or not security.verify_password(credentials.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Wrong email or password")
    return Token(access_token=security.create_token(user["id"]))


# ----- the catalogue: open to everyone -----

@app.get("/products")
def read_products(
    search: str | None = Query(default=None, max_length=50),
    in_stock_only: bool = False,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> ProductPage:
    items, total = catalog.list_products(search, in_stock_only, limit, offset)
    return {"items": items, "total": total}


@app.get("/products/{product_id}")
def read_product(product_id: int) -> Product:
    product = catalog.get_product(product_id)
    if product is None or not product["is_active"]:
        raise HTTPException(status_code=404, detail=f"Product {product_id} not found")
    return product


@app.post("/products", status_code=201)
def create_product(product: ProductCreate, admin: dict = Depends(admin_user)) -> Product:
    try:
        product_id = catalog.create_product(
            product.name, product.description, product.price_paise, product.stock
        )
    except database.DuplicateError as error:
        raise HTTPException(status_code=409, detail=str(error)) from None
    return catalog.get_product(product_id)


@app.patch("/products/{product_id}")
def update_product(
    product_id: int, changes: ProductUpdate, admin: dict = Depends(admin_user)
) -> Product:
    values = {key: value for key, value in changes.model_dump(exclude_unset=True).items()
              if value is not None}
    try:
        found = catalog.update_product(product_id, values)
    except database.DuplicateError as error:
        raise HTTPException(status_code=409, detail=str(error)) from None
    if not found:
        raise HTTPException(status_code=404, detail=f"Product {product_id} not found")
    return catalog.get_product(product_id)


# ----- the cart: each customer sees only their own -----

@app.get("/cart")
def read_cart(user: dict = Depends(current_user)) -> Cart:
    return cart.get_cart(user["id"])


@app.put("/cart/items/{product_id}")
def put_cart_item(
    product_id: int, body: CartQuantity, user: dict = Depends(current_user)
) -> Cart:
    try:
        cart.set_item(user["id"], product_id, body.quantity)
    except cart.ProductUnavailableError as error:
        raise HTTPException(status_code=404, detail=str(error)) from None
    return cart.get_cart(user["id"])


@app.delete("/cart/items/{product_id}")
def delete_cart_item(product_id: int, user: dict = Depends(current_user)) -> Cart:
    if not cart.remove_item(user["id"], product_id):
        raise HTTPException(status_code=404, detail="That product is not in your cart")
    return cart.get_cart(user["id"])


# ----- orders -----

@app.post("/orders", status_code=201)
def place_order(background: BackgroundTasks, user: dict = Depends(current_user)) -> Order:
    try:
        order_id = orders.checkout(user["id"])
    except orders.EmptyCartError as error:
        raise HTTPException(status_code=400, detail=str(error)) from None
    except orders.OutOfStockError as error:
        raise HTTPException(status_code=409, detail=str(error)) from None
    order = orders.get_order(order_id)
    logger.info("User %s placed order %s", user["id"], order_id)
    background.add_task(notify.announce_order, user["email"], order)
    return order


@app.get("/orders")
def read_orders(user: dict = Depends(current_user)) -> list[Order]:
    return orders.list_orders(user["id"])


@app.get("/orders/{order_id}")
def read_order(order_id: int, user: dict = Depends(current_user)) -> Order:
    return own_order_or_404(order_id, user)


@app.post("/orders/{order_id}/cancel")
def cancel_order(order_id: int, user: dict = Depends(current_user)) -> Order:
    own_order_or_404(order_id, user)
    try:
        orders.change_status(order_id, "cancelled")
    except orders.StatusError as error:
        raise HTTPException(status_code=409, detail=str(error)) from None
    return orders.get_order(order_id)


# ----- administrators -----

@app.get("/admin/orders")
def read_all_orders(admin: dict = Depends(admin_user)) -> list[Order]:
    return orders.list_orders()


@app.put("/admin/orders/{order_id}/status")
def set_order_status(
    order_id: int, change: StatusChange, admin: dict = Depends(admin_user)
) -> Order:
    try:
        found = orders.change_status(order_id, change.status)
    except orders.StatusError as error:
        raise HTTPException(status_code=409, detail=str(error)) from None
    if not found:
        raise HTTPException(status_code=404, detail=f"Order {order_id} not found")
    logger.info("Admin %s moved order %s to %s", admin["id"], order_id, change.status)
    return orders.get_order(order_id)
