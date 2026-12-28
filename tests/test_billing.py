from datetime import date

import pytest

from app.billing import payment_date_for, get_next_payment_date


@pytest.mark.parametrize(
    "anchor, cycle, k, expected",
    [
        (date(2027, 1, 31), "miesięczny", 0, date(2027, 1, 31)),
        (date(2027, 1, 31), "miesięczny", 1, date(2027, 2, 28)),
        (date(2027, 1, 31), "miesięczny", 2, date(2027, 3, 31)),
        (date(2027, 1, 31), "miesięczny", 3, date(2027, 4, 30)),
        (date(2027, 1, 31), "miesięczny", 13, date(2028, 2, 29)),
        (date(2028, 2, 29), "roczny", 0, date(2028, 2, 29)),
        (date(2028, 2, 29), "roczny", 1, date(2029, 2, 28)),
        (date(2028, 2, 29), "roczny", 4, date(2032, 2, 29)),
    ],
)
def test_payment_date_for(anchor, cycle, k, expected):
    assert payment_date_for(anchor, cycle, k) == expected


@pytest.mark.parametrize(
    "anchor, cycle, after, expected",
    [
        (date(2027, 1, 31), "miesięczny", date(2027, 2, 15), date(2027, 2, 28)),
        (date(2027, 1, 31), "miesięczny", date(2027, 2, 28), date(2027, 2, 28)),
        (date(2027, 1, 31), "miesięczny", date(2027, 3, 1), date(2027, 3, 31)),
        (date(2027, 1, 31), "miesięczny", date(2026, 12, 1), date(2027, 1, 31)),
        (date(2027, 1, 31), "miesięczny", date(2027, 1, 31), date(2027, 1, 31)),
        (date(2027, 1, 31), "miesięczny", date(2028, 2, 1), date(2028, 2, 29)),
        (date(2027, 1, 30), "miesięczny", date(2028, 2, 1), date(2028, 2, 29)),
        (date(2026, 12, 15), "miesięczny", date(2026, 12, 16), date(2027, 1, 15)),
        (date(2028, 2, 29), "roczny", date(2028, 3, 1), date(2029, 2, 28)),
        (date(2028, 2, 29), "roczny", date(2029, 2, 28), date(2029, 2, 28)),
        (date(2028, 2, 29), "roczny", date(2031, 3, 1), date(2032, 2, 29)),
    ],
)
def test_get_next_payment_date(anchor, cycle, after, expected):
    assert get_next_payment_date(anchor, cycle, after) == expected
