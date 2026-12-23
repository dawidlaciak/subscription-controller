from fastapi import HTTPException, status
from typing import NoReturn


def raise_not_found_error(object_type: str) -> NoReturn:
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail=f"{object_type} not found."
    )
