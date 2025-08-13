from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from sqlalchemy import select, and_, or_
from app.db import get_db
from app.models import Transaction, Client, User, Service, Status, AuditLog
from app.schemas import TransactionCreate, TransactionOut
from app.auth import require_roles
from app.utils.alerts import evaluate_transaction_alerts
from reportlab.pdfgen import canvas
import io

router = APIRouter(prefix="/transactions", tags=["transactions"])

@router.post("", response_model=TransactionOut)
def create_txn(payload: TransactionCreate,
               db: Session = Depends(get_db),
               user: User = Depends(require_roles("agent","supervisor"))):
    client = db.get(Client, payload.client_id)
    if not client:
        raise HTTPException(404, "Client introuvable")
    t = Transaction(
        client_id=payload.client_id,
        agent_id=user.id,
        service=Service(payload.service),
        amount=payload.amount,
        currency=payload.currency,
        reference=payload.reference,
        status=Status.pending
    )
    db.add(t); db.commit(); db.refresh(t)
    db.add(AuditLog(entity="transaction", entity_id=t.id, action="created", payload=None)); db.commit()
    evaluate_transaction_alerts(db, t)
    return t

@router.get("/{tx_id}", response_model=TransactionOut)
def get_txn(tx_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles("agent","supervisor"))):
    t = db.get(Transaction, tx_id)
    if not t: raise HTTPException(404, "Transaction introuvable")
    return t

@router.get("", response_model=list[TransactionOut])
def search_txn(
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("agent","supervisor")),
    client_name: str | None = None,
    service: str | None = Query(None, pattern="^(RIA|WU|MG)$"),
    status: str | None = Query(None, pattern="^(pending|validated|canceled)$"),
    date_from: str | None = None,
    date_to: str | None = None
):
    q = db.query(Transaction)
    if client_name:
        q = q.join(Client).filter(Client.name.ilike(f"%{client_name}%"))
    if service:
        q = q.filter(Transaction.service==service)
    if status:
        q = q.filter(Transaction.status==status)
    if date_from:
        q = q.filter(Transaction.created_at >= date_from)
    if date_to:
        q = q.filter(Transaction.created_at <= date_to)
    return q.order_by(Transaction.created_at.desc()).limit(200).all()

@router.post("/{tx_id}/status/{new_status}", response_model=TransactionOut)
def update_status(tx_id: int, new_status: str,
                  db: Session = Depends(get_db),
                  user: User = Depends(require_roles("agent","supervisor"))):
    if new_status not in ("pending","validated","canceled"):
        raise HTTPException(400, "Statut invalide")
    t = db.get(Transaction, tx_id)
    if not t: raise HTTPException(404, "Transaction introuvable")
    t.status = new_status
    db.add(t); db.commit(); db.refresh(t)
    db.add(AuditLog(entity="transaction", entity_id=t.id, action="status_changed", payload=new_status)); db.commit()
    return t

@router.get("/{tx_id}/receipt.pdf")
def receipt_pdf(tx_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles("agent","supervisor"))):
    t = db.get(Transaction, tx_id)
    if not t: raise HTTPException(404, "Transaction introuvable")
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer)
    c.drawString(50, 800, "Reçu de transaction")
    c.drawString(50, 780, f"Référence: {t.reference}")
    c.drawString(50, 760, f"Service: {t.service}")
    c.drawString(50, 740, f"Montant: {t.amount} {t.currency}")
    c.drawString(50, 720, f"Statut: {t.status}")
    c.showPage(); c.save()
    buffer.seek(0)
    db.add(AuditLog(entity="transaction", entity_id=t.id, action="receipt_generated", payload="pdf")); db.commit()
    return Response(content=buffer.read(), media_type="application/pdf")
@router.get("/{tx_id}/receipt.json")
def receipt_json(tx_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles("agent","supervisor"))):
    t = db.get(Transaction, tx_id)
    if not t: raise HTTPException(404, "Transaction introuvable")
    data = {
        "reference": t.reference,
        "service": str(t.service),
        "amount": float(t.amount),
        "currency": t.currency,
        "status": str(t.status),
        "client": {"id": t.client.id, "name": t.client.name, "country": t.client.country},
        "created_at": t.created_at.isoformat()
    }
    db.add(AuditLog(entity="transaction", entity_id=t.id, action="receipt_generated", payload="json")); db.commit()
    return data
