import logging

from datetime import date
from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import SessionLocal
from .models import Subscription
from .services import refresh_next_payment
from .utils import today_utc

logger = logging.getLogger(__name__)

def update_next_payment_dates(db: Session, today: date) -> int:
    """Aktualizuje kolumnę next_payment_date w rekordach, w których next_payment_date < today."""
    subscriptions = db.scalars(select(Subscription).where(Subscription.next_payment_date < today)).all()

    for subscription in subscriptions:
        refresh_next_payment(subscription, today)
    db.commit()

    return len(subscriptions)


def run_refresh_job() -> None:
    db = SessionLocal()
    try:
        refreshed = update_next_payment_dates(db, today_utc())
        logger.info("Odświeżono %d rekordów", refreshed)
    finally:
        db.close()
