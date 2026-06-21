from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import ClientCreate, ClientRead, ClientUpdate
from app.services import clients as client_service

router = APIRouter(prefix="/clients", tags=["clients"])


@router.post("", response_model=ClientRead, status_code=status.HTTP_201_CREATED)
def create_client(payload: ClientCreate, db: Session = Depends(get_db)):
    return client_service.create(db, payload)


@router.get("", response_model=list[ClientRead])
def list_clients(db: Session = Depends(get_db)):
    return client_service.list_all(db)


@router.get("/{client_id}", response_model=ClientRead)
def get_client(client_id: int, db: Session = Depends(get_db)):
    return client_service.get_or_404(db, client_id)


@router.patch("/{client_id}", response_model=ClientRead)
def update_client(client_id: int, payload: ClientUpdate, db: Session = Depends(get_db)):
    return client_service.update(db, client_id, payload)


@router.delete("/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_client(client_id: int, db: Session = Depends(get_db)) -> Response:
    client_service.delete(db, client_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
