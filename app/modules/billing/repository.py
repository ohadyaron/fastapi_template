# app/modules/billing/repository.py
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.billing.models import Invoice


class InvoiceRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, invoice_id: int) -> Optional[Invoice]:
        query = select(Invoice).where(Invoice.id == invoice_id)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def get_by_user_id(self, user_id: int) -> list[Invoice]:
        query = select(Invoice).where(Invoice.user_id == user_id)
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def create(self, invoice_data: dict) -> Invoice:
        invoice = Invoice(**invoice_data)
        self.db.add(invoice)
        await self.db.flush()
        return invoice
