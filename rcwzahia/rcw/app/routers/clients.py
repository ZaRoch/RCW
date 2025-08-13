from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import Client
from app.schemas import ClientCreate, ClientOut
from app.auth import require_roles

router = APIRouter(prefix="/clients", tags=["clients"])

@router.post("", response_model=ClientOut)
def create_client(payload: ClientCreate,
                  db: Session = Depends(get_db),
                  user = Depends(require_roles("agent","supervisor"))):
    c = Client(name=payload.name, country=payload.country, phone=payload.phone)
    db.add(c); db.commit(); db.refresh(c)
    return c

@router.get("/{client_id}", response_model=ClientOut)
def get_client(client_id: int,
               db: Session = Depends(get_db),
               user = Depends(require_roles("agent","supervisor"))):
    c = db.get(Client, client_id)
    if not c: raise HTTPException(404, "Client introuvable")
    return c
