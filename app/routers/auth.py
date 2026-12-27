from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session
from typing import Annotated

from ..database import get_db
from ..models import User
from ..schemas import UserAuthenticationResponse
from ..security import verify_password, create_token
from ..utils import raise_incorrect_username_or_password

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/login", response_model=UserAuthenticationResponse, status_code=status.HTTP_200_OK
)
def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Session = Depends(get_db),
):
    user = db.scalar(select(User).where(User.email == form_data.username.lower()))

    if not user:
        raise_incorrect_username_or_password()

    if not verify_password(form_data.password, user.hashed_password):
        raise_incorrect_username_or_password()

    return {"access_token": create_token(user.id), "token_type": "bearer"}
