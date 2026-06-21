from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app import models
from app.schemas import OrderCreate, OrderStatusUpdate
from app.services import clients, products


def get_or_404(db: Session, order_id: int) -> models.Order:
    order = db.scalar(_order_query().where(models.Order.id == order_id))
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


def create(db: Session, payload: OrderCreate) -> models.Order:
    clients.get_or_404(db, payload.client_id)
    order = models.Order(
        client_id=payload.client_id,
        total_amount=Decimal("0"),
        status=models.OrderStatus.NEW,
    )
    total = Decimal("0")

    for item in payload.items:
        product = products.get_or_404(db, item.product_id)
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
    return get_or_404(db, order.id)


def list_all(db: Session) -> list[models.Order]:
    return list(db.scalars(_order_query().order_by(models.Order.id)))


def update_status(
    db: Session, order_id: int, payload: OrderStatusUpdate
) -> models.Order:
    order = get_or_404(db, order_id)
    allowed_statuses = {
        models.OrderStatus.NEW: {models.OrderStatus.PAID, models.OrderStatus.CANCELLED},
        models.OrderStatus.PAID: set(),
        models.OrderStatus.CANCELLED: set(),
    }
    if payload.status != order.status and payload.status not in allowed_statuses[order.status]:
        raise HTTPException(status_code=409, detail="Invalid order status transition")

    order.status = payload.status
    db.commit()
    return get_or_404(db, order_id)


def _order_query():
    return select(models.Order).options(selectinload(models.Order.items))
