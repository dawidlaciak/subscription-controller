from datetime import date

import pytest

from app.billing import payment_date_for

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