from datetime import date
from decimal import Decimal

import pytest

from app.maintenance import update_next_payment_dates
from app.models import Subscription

TODAY = date(2027, 2, 15)


def create_default_subscription(**overrides) -> Subscription:
    data = {
        "name": "Netflix",
        "price": Decimal("55.00"),
        "currency": "PLN",
        "cycle": "miesięczny",
        "first_payment_date": date(2027, 1, 31),
        "next_payment_date": date(2027, 1, 31),
        "category": "rozrywka",
        "user_id": 1,
    }
    data.update(overrides)
    return Subscription(**data)


@pytest.mark.parametrize(
    "cycle, first_payment_date, stored_date, expected_date, expected_count",
    [
        # termin w przeszłości: przesuwamy, dzień wraca do 28 (luty), nie dryfuje
        ("miesięczny", date(2027, 1, 31), date(2027, 1, 31), date(2027, 2, 28), 1),
        # termin dzisiaj: płatność jest jeszcze nadchodząca, bez zmian
        ("miesięczny", date(2027, 1, 31), TODAY, TODAY, 0),
        # termin w przyszłości: bez zmian
        ("miesięczny", date(2027, 1, 31), date(2027, 3, 31), date(2027, 3, 31), 0),
        # cykl roczny, kotwica 29 lutego: w roku nieprzestępnym wypada 28 lutego
        ("roczny", date(2024, 2, 29), date(2027, 2, 14), date(2027, 2, 28), 1),
        # kotwica z dawnej przeszłości: pętla dojeżdża do właściwego terminu
        ("miesięczny", date(2020, 1, 31), date(2027, 1, 31), date(2027, 2, 28), 1),
    ],
)
def test_update_next_payment_dates(
    db, cycle, first_payment_date, stored_date, expected_date, expected_count
):
    subscription = create_default_subscription(
        cycle=cycle,
        first_payment_date=first_payment_date,
        next_payment_date=stored_date,
    )
    db.add(subscription)
    db.commit()

    refreshed = update_next_payment_dates(db, TODAY)

    db.refresh(subscription)
    assert refreshed == expected_count
    assert subscription.next_payment_date == expected_date


def test_update_next_payment_dates_is_idempotent(db):
    db.add(create_default_subscription(next_payment_date=date(2027, 1, 31)))
    db.commit()

    first_run = update_next_payment_dates(db, TODAY)
    second_run = update_next_payment_dates(db, TODAY)

    assert first_run == 1
    assert second_run == 0


def test_update_next_payment_dates_handles_many_records(db):
    db.add_all(
        [
            create_default_subscription(next_payment_date=date(2027, 1, 31)),
            create_default_subscription(next_payment_date=TODAY),
            create_default_subscription(next_payment_date=date(2027, 3, 31)),
        ]
    )
    db.commit()

    assert update_next_payment_dates(db, TODAY) == 1