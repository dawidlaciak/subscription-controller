import jwt
import logging

from datetime import datetime, timedelta, timezone
from pwdlib import PasswordHash
from pwdlib.exceptions import HashVerificationError, UnknownHashError
from secrets import token_urlsafe

from .config import settings

password_hash = PasswordHash.recommended()

def hash_password(password: str) -> str:
    hashed_password = password_hash.hash(password)
    return hashed_password

# Zmienna używana do weryfikacji nieistniejącego użytkownika w celu 
# wyrównania czasu odpowiedzi przy logowaniu, aby nie dało się dojść
# do tego czy podana nazwa użytkownika istnieje w systemie
FAKE_HASHED_PASSWORD = hash_password(token_urlsafe(16))

def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        verification_result = password_hash.verify(plain_password, hashed_password)
    except (HashVerificationError):
        return False
    except UnknownHashError:
        logging.warning("Podana wartość nie jest prawidłowym hashem.")
        return False

    return verification_result


def create_token(user_id: int) -> str:
    exp = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    token = jwt.encode(
        {"sub": str(user_id), "exp": exp},
        settings.SECRET_KEY.get_secret_value(),
        algorithm=settings.ALGORITHM,
    )
    return token

