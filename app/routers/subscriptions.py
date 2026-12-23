from datetime import date
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Subscription
from ..schemas import SubscriptionRead, SubscriptionCreate

router = APIRouter(prefix="/subscriptions", tags=["subscriptions"])


SUBSCRIPTIONS: list[SubscriptionRead] = [
    SubscriptionRead(
        id=1,
        name="Netflix",
        price=Decimal("55.00"),
        currency="PLN",
        cycle="miesięczny",
        next_payment_date=date(2027, 1, 1),
        category="rozrywka",
    ),
    SubscriptionRead(
        id=2,
        name="Fitatu",
        price=Decimal("250.00"),
        currency="PLN",
        cycle="roczny",
        next_payment_date=date(2027, 1, 1),
        category="zdrowie",
    ),
]


SUBSCRIPTIONS_INDEX = 3


@router.get(
    "",
    response_model=list[SubscriptionRead],
    status_code=status.HTTP_200_OK,
)
def read_all_subscriptions(db: Session = Depends(get_db)):
    subscriptions = db.scalars(select(Subscription).order_by(Subscription.id)).all()
    return subscriptions


@router.post(
    "",
    response_model=SubscriptionRead,
    status_code=status.HTTP_201_CREATED,
)
def create_subscription(
    request_subscription: SubscriptionCreate, db: Session = Depends(get_db)
):
    new_subscription = Subscription(**request_subscription.model_dump())
    db.add(new_subscription)
    db.commit()
    db.refresh(new_subscription)
    return new_subscription


@router.get(
    "/{subscription_id}",
    response_model=SubscriptionRead,
    status_code=status.HTTP_200_OK,
)
def read_subscription(db: Session = Depends(get_db), subscription_id: int = Path(gt=0)):
    subscription = db.get(Subscription, subscription_id)

    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Subscription not found."
        )

    return subscription


@router.put(
    "/{subscription_id}",
    response_model=SubscriptionRead,
    status_code=status.HTTP_200_OK,
)
def edit_subscription(
    request_subscription: SubscriptionCreate,
    db: Session = Depends(get_db),
    subscription_id: int = Path(gt=0),
):

    subscription = db.get(Subscription, subscription_id)

    if subscription is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Subscription not found."
        )

    subscription.name = request_subscription.name
    subscription.price = request_subscription.price
    subscription.currency = request_subscription.currency
    subscription.cycle = request_subscription.cycle
    subscription.next_payment_date = request_subscription.next_payment_date
    subscription.category = request_subscription.category

    db.add(subscription)
    db.commit()
    db.refresh(subscription)

    return subscription


@router.delete("/{subscription_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subscription(subscription_id: int = Path(gt=0)):
    for index, subscription in enumerate(SUBSCRIPTIONS):
        if subscription.id == subscription_id:
            del SUBSCRIPTIONS[index]
            return

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Subscription not found.",
    )
