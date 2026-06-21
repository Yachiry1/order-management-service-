from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import models
from app.schemas import ClientCreate, ClientUpdate


def get_or_404(db: Session, client_id: int) -> models.Client:
    client = db.get(models.Client, client_id)
    if client is None:
        raise HTTPException(status_code=404, detail="Client not found")
    return client


def create(db: Session, payload: ClientCreate) -> models.Client:
    client = models.Client(**payload.model_dump())
    db.add(client)
    _commit_or_email_conflict(db)
    db.refresh(client)
    return client


def list_all(db: Session) -> list[models.Client]:
    return list(db.scalars(select(models.Client).order_by(models.Client.id)))


def update(db: Session, client_id: int, payload: ClientUpdate) -> models.Client:
    client = get_or_404(db, client_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(client, field, value)
    _commit_or_email_conflict(db)
    db.refresh(client)
    return client


def delete(db: Session, client_id: int) -> None:
    db.delete(get_or_404(db, client_id))
    db.commit()


def _commit_or_email_conflict(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Client email already exists") from None
