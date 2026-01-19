from fastapi import APIRouter, Depends
from app.core.deps import (require_vendor, require_customer)
from app.models.user import User

router = APIRouter(
    prefix="/vendors",
    tags=["Vendors"],
)


@router.get("/dashboard")
def vendor_dashboard(
    vendor: User = Depends(require_vendor),
):
    return {
        "message": f"Welcome vendor {vendor.email}",
    }

@router.get("/customer-area")
def customer_area(
    customer: User = Depends(require_customer),
):
    return {"ok": True}
