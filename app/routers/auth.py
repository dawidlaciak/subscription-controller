from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from pwdlib.exceptions import UnknownHashError
from sqlalchemy import select
from sqlalchemy.orm import Session
from typing import Annotated

from ..database import get_db
from ..models import User
from ..schemas import EMAIL_MAX_LENGTH, PASSWORD_MAX_LENGTH, UserAuthenticationResponse
from ..security import create_token, FAKE_HASHED_PASSWORD, verify_password
from ..utils import raise_incorrect_username_or_password

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/login", response_model=UserAuthenticationResponse, status_code=status.HTTP_200_OK
)
def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Session = Depends(get_db),
):
    if len(form_data.username) >= EMAIL_MAX_LENGTH or len(form_data.password) > PASSWORD_MAX_LENGTH:
         raise_incorrect_username_or_password()
    
    user = db.scalar(select(User).where(User.email == form_data.username.lower()))

    if not user:
        # Wynik jest celowo ignorowany, wywołanie weryfikacji ma wyrównać czas odpowiedzi
        verify_password(form_data.password, FAKE_HASHED_PASSWORD)
        raise_incorrect_username_or_password()

    if not verify_password(form_data.password, user.hashed_password):
        raise_incorrect_username_or_password()

    return {"access_token": create_token(user.id), "token_type": "bearer"}
