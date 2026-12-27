from fastapi import APIRouter, Depends, Path, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..dependencies import get_current_user
from ..models import Subscription, User
from ..schemas import SubscriptionRead, SubscriptionCreate
from ..utils import get_current_user_subscription_or_404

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
    db.add(new_subscription)
    db.commit()
    db.refresh(new_subscription)
    return new_subscription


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
