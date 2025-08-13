from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db import get_db
from app.models import Transaction, Client
from app.auth import require_roles

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

@router.get("/totals")
def totals(db: Session = Depends(get_db), user=Depends(require_roles("supervisor", "agent"))):
    # total global
    total_amount = db.query(func.coalesce(func.sum(Transaction.amount), 0)).scalar() or 0

    # par service
    by_service_q = (
        db.query(Transaction.service, func.coalesce(func.sum(Transaction.amount), 0))
          .group_by(Transaction.service)
          .all()
    )
    by_service = {str(s): float(a) for s, a in by_service_q}

    # par devise
    by_currency_q = (
        db.query(Transaction.currency, func.coalesce(func.sum(Transaction.amount), 0))
          .group_by(Transaction.currency)
          .all()
    )
    by_currency = {c: float(a) for c, a in by_currency_q}

    # par pays (via Client.country)
    by_country_q = (
        db.query(Client.country, func.coalesce(func.sum(Transaction.amount), 0))
          .join(Transaction, Transaction.client_id == Client.id)
          .group_by(Client.country)
          .all()
    )
    by_country = {country: float(a) for country, a in by_country_q}

    return {
        "total_amount": float(total_amount),
        "by_service": by_service,
        "by_currency": by_currency,
        "by_country": by_country,
    }
