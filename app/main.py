from decimal import Decimal

from fastapi import Depends, FastAPI, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.database import Base, engine
from app import models
from app.database import get_db
from app.schemas import (
    ClientCreate,
    ClientRead,
    ClientUpdate,
    OrderCreate,
    OrderRead,
    ProductCreate,
    ProductRead,
    ProductUpdate,
)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Order Service API",
    version="0.1.0",
    description="A small order accounting service for business systems.",
)


@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    """Return service availability status."""
    return {"status": "ok"}


def get_client_or_404(db: Session, client_id: int) -> models.Client:
    client = db.get(models.Client, client_id)
    if client is None:
        raise HTTPException(status_code=404, detail="Client not found")
    return client


def get_product_or_404(db: Session, product_id: int) -> models.Product:
    product = db.get(models.Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.post("/clients", response_model=ClientRead, status_code=status.HTTP_201_CREATED, tags=["clients"])
def create_client(payload: ClientCreate, db: Session = Depends(get_db)) -> models.Client:
    client = models.Client(**payload.model_dump())
    db.add(client)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Client email already exists") from None
    db.refresh(client)
    return client


@app.get("/clients", response_model=list[ClientRead], tags=["clients"])
def list_clients(db: Session = Depends(get_db)) -> list[models.Client]:
    return list(db.scalars(select(models.Client).order_by(models.Client.id)))


@app.get("/clients/{client_id}", response_model=ClientRead, tags=["clients"])
def get_client(client_id: int, db: Session = Depends(get_db)) -> models.Client:
    return get_client_or_404(db, client_id)


@app.patch("/clients/{client_id}", response_model=ClientRead, tags=["clients"])
def update_client(client_id: int, payload: ClientUpdate, db: Session = Depends(get_db)) -> models.Client:
    client = get_client_or_404(db, client_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(client, field, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Client email already exists") from None
    db.refresh(client)
    return client


@app.delete("/clients/{client_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["clients"])
def delete_client(client_id: int, db: Session = Depends(get_db)) -> Response:
    db.delete(get_client_or_404(db, client_id))
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.post("/products", response_model=ProductRead, status_code=status.HTTP_201_CREATED, tags=["products"])
def create_product(payload: ProductCreate, db: Session = Depends(get_db)) -> models.Product:
    product = models.Product(**payload.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@app.get("/products", response_model=list[ProductRead], tags=["products"])
def list_products(db: Session = Depends(get_db)) -> list[models.Product]:
    return list(db.scalars(select(models.Product).order_by(models.Product.id)))


@app.get("/products/{product_id}", response_model=ProductRead, tags=["products"])
def get_product(product_id: int, db: Session = Depends(get_db)) -> models.Product:
    return get_product_or_404(db, product_id)


@app.patch("/products/{product_id}", response_model=ProductRead, tags=["products"])
def update_product(product_id: int, payload: ProductUpdate, db: Session = Depends(get_db)) -> models.Product:
    product = get_product_or_404(db, product_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(product, field, value)
    db.commit()
    db.refresh(product)
    return product


@app.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["products"])
def delete_product(product_id: int, db: Session = Depends(get_db)) -> Response:
    product = get_product_or_404(db, product_id)
    if product.order_items:
        raise HTTPException(status_code=409, detail="Product belongs to an order")
    db.delete(product)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.post("/orders", response_model=OrderRead, status_code=status.HTTP_201_CREATED, tags=["orders"])
def create_order(payload: OrderCreate, db: Session = Depends(get_db)) -> models.Order:
    get_client_or_404(db, payload.client_id)
    order = models.Order(client_id=payload.client_id, total_amount=Decimal("0"))
    total = Decimal("0")
    for item in payload.items:
        product = get_product_or_404(db, item.product_id)
        order.items.append(
            models.OrderItem(
                product_id=product.id,
                quantity=item.quantity,
                price_at_order=product.price,
            )
        )
        total += product.price * item.quantity
    order.total_amount = total
    db.add(order)
    db.commit()
    return db.scalar(
        select(models.Order)
        .options(selectinload(models.Order.items))
        .where(models.Order.id == order.id)
    )


@app.get("/orders", response_model=list[OrderRead], tags=["orders"])
def list_orders(db: Session = Depends(get_db)) -> list[models.Order]:
    return list(
        db.scalars(
            select(models.Order)
            .options(selectinload(models.Order.items))
            .order_by(models.Order.id)
        )
    )


@app.get("/orders/{order_id}", response_model=OrderRead, tags=["orders"])
def get_order(order_id: int, db: Session = Depends(get_db)) -> models.Order:
    order = db.scalar(
        select(models.Order)
        .options(selectinload(models.Order.items))
        .where(models.Order.id == order_id)
    )
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order
