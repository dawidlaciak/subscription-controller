import jwt

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from typing import Annotated
from sqlalchemy.orm import Session

from .database import get_db
from .config import settings
from .models import User
from .utils import raise_invalid_token_error

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)], db: Session = Depends(get_db)
) -> User:
    try:
        decoded_token = jwt.decode(
            token,
            settings.SECRET_KEY.get_secret_value(),
            options={"require": ["sub", "exp"]},
            algorithms=[settings.ALGORITHM],
        )
    except jwt.InvalidTokenError:
        raise_invalid_token_error()

    try:
        sub = int(decoded_token["sub"])
    except (KeyError, ValueError):
        raise_invalid_token_error()

    user = db.get(User, sub)

    if user is None:
        raise_invalid_token_error()

    return user
