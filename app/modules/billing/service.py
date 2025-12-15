# app/modules/billing/service.py
from typing import Any  # Used for EventBus and other optional dependencies

from app.modules.billing.models import Invoice
from app.modules.billing.repository import InvoiceRepository
from app.modules.billing.schemas import InvoiceCreate


class BillingService:
    def __init__(self, invoice_repo: InvoiceRepository, event_bus: Any):
        self.invoice_repo = invoice_repo
        self.event_bus = event_bus

    async def create_invoice(self, invoice_data: InvoiceCreate) -> Invoice:
        # Business Logic Example: Apply a fixed processing fee
        data = invoice_data.model_dump()
        data["amount"] = round(data["amount"] * 1.05, 2)

        new_invoice = await self.invoice_repo.create(data)

        # 📣 Optional: Publish an event after creation
        # await self.event_bus.publish(InvoiceCreatedEvent(invoice_id=new_invoice.id, ...))

        return new_invoice

    async def process_payment(self, invoice_id: int) -> Invoice:
        invoice = await self.invoice_repo.get_by_id(invoice_id)
        if not invoice:
            raise ValueError("Invoice not found")

        if invoice.status == "paid":
            raise ValueError("Invoice already paid")

        # ⚠️ Integration Point: Call actual payment gateway here
        # payment_result = await payment_gateway.charge(invoice.amount)

        # Business Logic: Update status based on result
        invoice.status = "paid"  # type: ignore[assignment]
        self.invoice_repo.db.add(invoice)  # Add to session to mark as modified

        # The database commit happens automatically via the get_db_session dependency in the router
        return invoice
