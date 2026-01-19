import uuid
from sqlalchemy import String, Boolean, Integer, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base

class Service(Base):
    __tablename__ = "services"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    vendor_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("vendor_profiles.id"))
    name: Mapped[str] = mapped_column(String)
    description: Mapped[str]
    price: Mapped[int]
    currency: Mapped[str] = mapped_column(default="NGN")
    appointment_type: Mapped[str]
    slot_length_minutes: Mapped[int | None]
    availability_rules: Mapped[dict] = mapped_column(JSON)
    require_online_payment: Mapped[bool] = mapped_column(Boolean, default=True)
    allow_offline_payment: Mapped[bool] = mapped_column(Boolean, default=False)
