# app/modules/billing/router.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db_session
from app.modules.billing.repository import InvoiceRepository
from app.modules.billing.schemas import InvoiceCreate, InvoiceResponse
from app.modules.billing.service import BillingService

# Assume EventBus and its dependency helper are defined in app.core
# from app.core.dependencies import get_event_bus


router = APIRouter()


# Dependency Helper to configure the Service
def get_billing_service(
    db: AsyncSession = Depends(get_db_session),
    # event_bus: Any = Depends(get_event_bus)
) -> BillingService:
    repo = InvoiceRepository(db=db)
    return BillingService(invoice_repo=repo, event_bus=None)  # Passing None for EventBus for now


@router.post("/", response_model=InvoiceResponse, status_code=201)
async def create_invoice_endpoint(
    invoice_in: InvoiceCreate, service: BillingService = Depends(get_billing_service)
):
    """Creates a new invoice and applies a processing fee."""
    return await service.create_invoice(invoice_in)


@router.post("/{invoice_id}/pay", response_model=InvoiceResponse)
async def process_invoice_payment_endpoint(
    invoice_id: int, service: BillingService = Depends(get_billing_service)
):
    """Marks an invoice as paid (simulating a payment gateway call)."""
    try:
        return await service.process_payment(invoice_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
