from fastapi import APIRouter, Depends
from app.core.deps import get_verified_user
from app.models.user import User
from app.schemas.user import UserOut

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=UserOut)
def read_me(
    user: User = Depends(get_verified_user),
):
    return user
