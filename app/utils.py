from datetime import date, datetime, timezone
from fastapi import HTTPException, status
from typing import NoReturn
from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Subscription


def raise_not_found_error(object_type: str) -> NoReturn:
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"{object_type} not found.",
    )


def raise_email_already_exists() -> NoReturn:
    raise HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail="User with provided email already exists.",
    )


def raise_incorrect_username_or_password() -> NoReturn:
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Incorrect username or password.",
    )


def raise_invalid_token_error() -> NoReturn:
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="WWW-Authenticate: Bearer",
    )


def get_current_user_subscription_or_404(
    db: Session, subscription_id: int, user_id: int
) -> Subscription:
    subscription = db.scalars(
        select(Subscription).where(
            Subscription.id == subscription_id, Subscription.user_id == user_id
        )
    ).first()

    if subscription is None:
        raise_not_found_error("Subscription")

    return subscription


def today_utc() -> date:
    return datetime.now(timezone.utc).date()