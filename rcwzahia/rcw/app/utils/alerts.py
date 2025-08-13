from sqlalchemy.orm import Session
from app.models import Alert, Transaction
from app.config import settings

def evaluate_transaction_alerts(db: Session, t: Transaction):
    reasons = []
    if float(t.amount) >= settings.alert_amount_threshold:
        reasons.append(f"Montant élevé >= {settings.alert_amount_threshold}")
    # TODO: ajouter règles (p.ex. multiples tentatives par client en 24h)
    for r in reasons:
        db.add(Alert(transaction_id=t.id, reason=r))
    if reasons:
        db.commit()
