from datetime import date

from .billing import get_next_payment_date
from .models import Subscription


def refresh_next_payment(subscription: Subscription, today: date) -> None:
    """Ustawia next_payment_date na najbliższy termin liczony od kotwicy."""
    subscription.next_payment_date = get_next_payment_date(
        subscription.first_payment_date, subscription.cycle, today
    )
