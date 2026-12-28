import calendar
from datetime import date

from .types import BillingCycle


def payment_date_for(anchor: date, cycle: BillingCycle, k: int) -> date:
    """Zwraca termin płatności numer k, liczony zawsze od kotwicy."""
    months_per_period = {"miesięczny": 1, "roczny": 12}
    total_months = anchor.year * 12 + (anchor.month - 1) + k * months_per_period[cycle]
    year, month_index = divmod(total_months, 12)
    month = month_index + 1
    last_day = calendar.monthrange(year, month)[1]
    day = min(anchor.day, last_day)
    return date(year, month, day)


def get_next_payment_date(anchor: date, cycle: BillingCycle, after: date) -> date:
    """Zwraca pierwszy termin płatności >= after."""
    k = 0
    while True:
        candidate = payment_date_for(anchor, cycle, k)
        if candidate >= after:
            return candidate
        k += 1
