from sqlalchemy.orm import Session
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete

from app.models.user import User
from app.models.refresh_token import RefreshToken
from app.models.password_reset import PasswordResetToken
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
)

import secrets
from datetime import datetime, timedelta

from app.models.verification import EmailVerificationToken
from app.services.email_service import send_verification_email


RESET_TOKEN_TTL_MINUTES = 30


async def register_user(
    db: AsyncSession,
    email: str,
    password: str,
) -> User:
    user = User(
        email=email,
        password_hash=hash_password(password),
        role="customer",
        is_email_verified=False,
    )

    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def authenticate_user(
    db: AsyncSession,
    email: str,
    password: str,
):
    result = await db.execute(
        select(User).where(User.email == email)
    )
    user = result.scalar_one_or_none()

    if not user or not user.password_hash:
        return None

    if not verify_password(password, user.password_hash):
        return None

    return await issue_tokens(db, user)


async def create_email_verification(
    db: AsyncSession,
    user,
):
    token = secrets.token_urlsafe(32)

    record = EmailVerificationToken(
        user_id=user.id,
        token=token,
        expires_at=datetime.utcnow() + timedelta(hours=24),
    )

    db.add(record)
    await db.commit()

    send_verification_email(user.email, token)


async def create_password_reset_token(
    db: AsyncSession,
    user: User,
) -> str:
    token = secrets.token_urlsafe(48)

    reset_token = PasswordResetToken(
        user_id=user.id,
        token=token,
        expires_at=datetime.utcnow() + timedelta(minutes=RESET_TOKEN_TTL_MINUTES),
    )

    db.add(reset_token)
    await db.commit()

    return token


async def reset_password(
    db: AsyncSession,
    token: str,
    new_password: str,
) -> bool:
    result = await db.execute(
        select(PasswordResetToken)
        .where(PasswordResetToken.token == token)
    )
    reset_token = result.scalar_one_or_none()

    if not reset_token or reset_token.expires_at < datetime.utcnow():
        return False

    result = await db.execute(
        select(User).where(User.id == reset_token.user_id)
    )
    user = result.scalar_one()

    user.password_hash = hash_password(new_password)

    # revoke all tokens for this user
    await db.execute(
        delete(PasswordResetToken)
        .where(PasswordResetToken.user_id == user.id)
    )

    await db.commit()
    return True


async def issue_tokens(db: AsyncSession, user: User):
    access_token = create_access_token(subject=user.id)
    refresh_token = create_refresh_token(subject=user.id)

    refresh_record = RefreshToken(
        user_id=user.id,
        token_hash=hash_password(refresh_token),
        expires_at=datetime.utcnow()
        + timedelta(days=7),
    )

    db.add(refresh_record)
    await db.commit()

    return access_token, refresh_token

