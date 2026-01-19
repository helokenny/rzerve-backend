from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from fastapi.security import OAuth2PasswordBearer

from app.core.database import get_db
from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    TokenResponse,
    ForgotPasswordRequest,
    ResetPasswordRequest,
)
from app.services.auth_service import (
    register_user,
    authenticate_user,
    create_password_reset_token,
    reset_password,
    create_email_verification,
    issue_tokens,
)
from app.core.deps import get_current_user
from app.models.user import User
from app.models.refresh_token import RefreshToken
from app.models.verification import EmailVerificationToken
from datetime import datetime
from app.core.deps import require_role
from app.models.user import UserRole
from app.core.security import (
    verify_password,
    decode_access_token,
)

router = APIRouter(
    prefix="/auth",
    tags=["auth"],
)


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


# ...existing code...
@router.post("/register", status_code=201)
async def register(
    data: RegisterRequest,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(User).where(User.email == data.email)
    )
    existing = result.scalar_one_or_none()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Email already registered",
        )

    user = await register_user(
        db,
        data.email,
        data.password,
    )

    await create_email_verification(db, user)

    return {"id": user.id, "email": user.email}
# ...existing code...

@router.post(
    "/login",
    response_model=TokenResponse,
)
async def login(
    data: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    token = await authenticate_user(
        db,
        data.email,
        data.password,
    )

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    return TokenResponse(access_token=token)


@router.get("/me")
async def me(user=Depends(get_current_user)):
    return user


@router.get("/verify-email")
async def verify_email(
    token: str,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(EmailVerificationToken).where(
            EmailVerificationToken.token == token
        )
    )
    record = result.scalar_one_or_none()

    if not record:
        raise HTTPException(
            status_code=400,
            detail="Invalid verification token",
        )

    if record.expires_at < datetime.utcnow():
        raise HTTPException(
            status_code=400,
            detail="Verification token expired",
        )

    user = await db.get(User, record.user_id)
    user.is_email_verified = True

    await db.execute(
        delete(EmailVerificationToken).where(
            EmailVerificationToken.id == record.id
        )
    )
    await db.commit()

    return {"message": "Email verified successfully"}


@router.post("/forgot-password")
async def forgot_password(
    payload: ForgotPasswordRequest,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(User).where(User.email == payload.email)
    )
    user = result.scalar_one_or_none()

    if user:
        token = await create_password_reset_token(db, user)
        print(f"Password reset link: https://yourapp/reset?token={token}")

    # Always return success (avoid email enumeration)
    return {"message": "If the email exists, a reset link was sent"}


@router.post("/reset-password")
async def reset_password_endpoint(
    payload: ResetPasswordRequest,
    db: AsyncSession = Depends(get_db),
):
    success = await reset_password(
        db,
        payload.token,
        payload.new_password,
    )

    if not success:
        raise HTTPException(status_code=400, detail="Invalid or expired token")

    return {"message": "Password reset successful"}


@router.post("/vendor-only")
async def vendor_endpoint(
    user=Depends(require_role(UserRole.vendor)),
):
    return {"ok": True}


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
):
    payload = decode_access_token(token)

    if payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid token")

    user_id = payload.get("sub")

    result = await db.execute(
        select(RefreshToken)
        .where(RefreshToken.user_id == user_id)
    )

    tokens = result.scalars().all()

    for record in tokens:
        if verify_password(token, record.token_hash):
            if record.expires_at < datetime.utcnow():
                raise HTTPException(401, "Expired refresh token")

            user = await db.get(User, user_id)
            access, refresh = await issue_tokens(db, user)
            return {"access_token": access}

    raise HTTPException(401, "Invalid refresh token")


@router.post("/logout")
async def logout(
    user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await db.execute(
        delete(RefreshToken).where(
            RefreshToken.user_id == user.id
        )
    )
    await db.commit()

    return {"message": "Logged out"}


