from datetime import datetime

from pydantic import BaseModel


class InvoiceQueued(BaseModel):
    id: str
    status: str


class Invoice(BaseModel):
    id: str
    filename: str
    status: str
    vendor_name: str | None = None
    invoice_number: str | None = None
    invoice_date: str | None = None
    due_date: str | None = None
    total: str | None = None
    tax: str | None = None
    currency: str | None = None
    payment_details: str | None = None
    confidence: float | None = None
    error: str | None = None
    created_at: datetime | None = None
    processed_at: datetime | None = None
    download_url: str | None = None


class ReprocessResult(BaseModel):
    queued: int
