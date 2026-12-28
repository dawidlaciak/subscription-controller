from datetime import timedelta
from fastapi import APIRouter, Depends, Path, status, Query
from sqlalchemy import select
from sqlalchemy.orm import Session
from typing import Annotated

from ..database import get_db
from ..dependencies import get_current_user
from ..models import Subscription, User
from ..schemas import SubscriptionRead, SubscriptionCreate
from ..services import refresh_next_payment
from ..utils import get_current_user_subscription_or_404, today_utc

router = APIRouter(prefix="/subscriptions", tags=["subscriptions"])


@router.get(
    "",
    response_model=list[SubscriptionRead],
    status_code=status.HTTP_200_OK,
)
def read_all_subscriptions(
    db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    subscriptions = db.scalars(
        select(Subscription)
        .where(Subscription.user_id == user.id)
        .order_by(Subscription.id)
    ).all()

    return subscriptions


@router.post(
    "",
    response_model=SubscriptionRead,
    status_code=status.HTTP_201_CREATED,
)
def create_subscription(
    request_subscription: SubscriptionCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    new_subscription = Subscription(
        user_id=user.id, **request_subscription.model_dump()
    )

    refresh_next_payment(new_subscription, today_utc())

    db.add(new_subscription)
    db.commit()
    db.refresh(new_subscription)
    return new_subscription


@router.get(
    "/upcoming", response_model=list[SubscriptionRead], status_code=status.HTTP_200_OK
)
def read_upcoming_subscriptions(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    days: Annotated[int, Query(gt=0, lt=366)] = 7,
):
    current_date = today_utc()
    upcoming_range = current_date + timedelta(days=days)
    upcoming_subscriptions = db.scalars(
        select(Subscription)
        .where(
            Subscription.next_payment_date.between(current_date, upcoming_range),
            Subscription.user_id == user.id,
        )
        .order_by(Subscription.next_payment_date)
    ).all()
    return upcoming_subscriptions


@router.get(
    "/{subscription_id}",
    response_model=SubscriptionRead,
    status_code=status.HTTP_200_OK,
)
def read_subscription(
    db: Session = Depends(get_db),
    subscription_id: int = Path(gt=0),
    user: User = Depends(get_current_user),
):
    subscription = get_current_user_subscription_or_404(db, subscription_id, user.id)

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
    user: User = Depends(get_current_user),
):
    subscription = get_current_user_subscription_or_404(db, subscription_id, user.id)

    changed_data = request_subscription.model_dump()

    for field, value in changed_data.items():
        setattr(subscription, field, value)

    refresh_next_payment(subscription, today_utc())

    db.commit()
    db.refresh(subscription)

    return subscription


@router.delete("/{subscription_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subscription(
    db: Session = Depends(get_db),
    subscription_id: int = Path(gt=0),
    user: User = Depends(get_current_user),
):
    subscription = get_current_user_subscription_or_404(db, subscription_id, user.id)

    db.delete(subscription)
    db.commit()
