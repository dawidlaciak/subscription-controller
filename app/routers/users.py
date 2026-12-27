from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..database import get_db
from ..dependencies import get_current_user
from ..models import User
from ..schemas import UserCreate, UserRead
from ..security import hash_password
from ..utils import raise_email_already_exists

router = APIRouter(prefix="/users", tags=["users"])


@router.post("", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user(request_user: UserCreate, db: Session = Depends(get_db)):
    if db.scalar(select(User).where(User.email == request_user.email)) is not None:
        raise_email_already_exists()

    hashed_password = hash_password(request_user.password)
    new_user = User(email=request_user.email, hashed_password=hashed_password)
    db.add(new_user)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise_email_already_exists()

    db.refresh(new_user)
    return new_user


@router.get("/me", response_model=UserRead, status_code=status.HTTP_200_OK)
def read_current_user(user: User = Depends(get_current_user)):
    return user
