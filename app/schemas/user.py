from pydantic import BaseModel, EmailStr
from uuid import UUID


class UserOut(BaseModel):
    id: UUID
    email: EmailStr
    role: str
    is_email_verified: bool

    class Config:
        from_attributes = True
