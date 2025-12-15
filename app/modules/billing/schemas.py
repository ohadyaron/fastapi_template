# app/modules/billing/schemas.py
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class InvoiceBase(BaseModel):
    user_id: int
    amount: float
    status: str


class InvoiceCreate(InvoiceBase):
    pass  # No extra fields for creation in this simple model


class InvoiceResponse(InvoiceBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
