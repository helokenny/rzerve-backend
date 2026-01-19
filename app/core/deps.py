import uuid

from fastapi import Depends, HTTPException, status
from jose import jwt, JWTError
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.security import OAuth2PasswordBearer

from app.core.database import get_db
from app.core.security import decode_access_token
from app.core.config import settings
from app.models.user import User
from app.models.user import UserRole

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

async def get_current_user(
    db: AsyncSession = Depends(get_db),
    token: str = Depends(oauth2_scheme),
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid authentication credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_access_token(token)
        user_id = uuid.UUID(payload.get("sub"))
        if user_id is None:
            raise credentials_exception
    except (JWTError, ValueError):
        raise credentials_exception

    result = await db.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    if not user:
        raise credentials_exception

    return user


def get_verified_user(
    user: User = Depends(get_current_user),
) -> User:
    if not user.is_email_verified:
        raise HTTPException(
            status_code=403,
            detail="Email not verified",
        )
    return user


def require_role(*roles: UserRole):
    def role_checker(
        user: User = Depends(get_current_user),
    ) -> User:
        if user.role not in roles:
            raise HTTPException(
                status_code=403,
                detail="Insufficient permissions",
            )
        return user

    return role_checker


def require_vendor(
    user=Depends(get_verified_user),
):
    if user.role != UserRole.vendor:
        raise HTTPException(
            status_code=403,
            detail="Vendor access required",
        )
    return user


def require_customer(
    user=Depends(get_verified_user),
):
    if user.role != UserRole.customer:
        raise HTTPException(
            status_code=403,
            detail="Customer access required",
        )
    return user
