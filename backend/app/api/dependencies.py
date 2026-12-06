from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import verify_token
from app.db.dependencies import get_db
from app.models.user import User


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:

    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or missing authentication token.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise unauthorized

    payload = verify_token(
        token=credentials.credentials,
        expected_type="access",
    )

    if payload is None:
        raise unauthorized

    try:
        user_id = int(payload["sub"])
    except (ValueError, TypeError):
        raise unauthorized

    if user_id <= 0:
        raise unauthorized

    user = db.execute(
        select(User).where(User.user_id == user_id)
    ).scalar_one_or_none()

    if user is None:
        raise unauthorized

    if payload.get("ver") != user.token_version:
        raise unauthorized

    if (
        user.account_status != "active"
        or not user.email_verified
        or not user.mobile_verified
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is not eligible for access.",
        )

    return user
