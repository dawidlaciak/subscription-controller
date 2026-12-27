import jwt

from datetime import datetime, timedelta, timezone
from pwdlib import PasswordHash
from pwdlib.exceptions import HashVerificationError

from .config import settings

password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    hashed_password = password_hash.hash(password)
    return hashed_password


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        verification_result = password_hash.verify(plain_password, hashed_password)
    except HashVerificationError:
        return False

    return verification_result


def create_token(user_id: int):
    exp = datetime.now(timezone.utc) + timedelta(minutes=settings.VALIDITY_PERIOD)
    token = jwt.encode(
        {"sub": str(user_id), "exp": exp},
        settings.SECRET_KEY.get_secret_value(),
        algorithm=settings.ALGORITHM,
    )
    return token
