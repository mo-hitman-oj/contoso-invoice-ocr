import logging
import os
import uuid

from fastapi import BackgroundTasks, Depends, FastAPI, File, HTTPException, UploadFile
from starlette.concurrency import run_in_threadpool

from . import db, storage
from .admin import router as admin_router
from .auth import require_api_key
from .config import settings
from .models import InvoiceQueued
from .pipeline import process_invoice

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
log = logging.getLogger("invoice-ocr")

app = FastAPI(title="Contoso Invoice OCR", version="0.6.0")
app.include_router(admin_router)

ALLOWED_TYPES = {"application/pdf", "image/png", "image/jpeg"}
MAX_BYTES = 10 * 1024 * 1024


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/invoices", dependencies=[Depends(require_api_key)], status_code=202, response_model=InvoiceQueued)
async def upload_invoice(
    background: BackgroundTasks,
    file: UploadFile = File(...),
    vendor_hint: str | None = None,
) -> dict:
    os.makedirs(settings.upload_dir, exist_ok=True)
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=415, detail="Only PDF, PNG or JPEG invoices are accepted")
    contents = await file.read(MAX_BYTES + 1)
    if len(contents) > MAX_BYTES:
        raise HTTPException(status_code=413, detail="Invoice larger than 10 MB")

    invoice_id = str(uuid.uuid4())
    # never trust the client's filename: keep only the base name and prefix it with our id
    stored_name = f"{invoice_id}-{os.path.basename(file.filename or 'invoice')}"
    local_path = os.path.join(settings.upload_dir, stored_name)
    with open(local_path, "wb") as fh:
        fh.write(contents)

    blob_url = await run_in_threadpool(storage.upload, invoice_id, stored_name, contents, file.content_type)
    await run_in_threadpool(db.insert_invoice, invoice_id, stored_name, blob_url, vendor_hint)
    background.add_task(process_invoice, invoice_id, local_path)
    log.info("Queued invoice %s (%s, %d bytes)", invoice_id, file.filename, len(contents))
    return {"id": invoice_id, "status": "queued"}


@app.get("/invoices", dependencies=[Depends(require_api_key)])
def list_invoices(status: str | None = None, limit: int = 100) -> list[dict]:
    return db.list_invoices(status=status, limit=min(limit, 500))


@app.get("/invoices/{invoice_id}", dependencies=[Depends(require_api_key)])
def get_invoice(invoice_id: str) -> dict:
    invoice = db.get_invoice(invoice_id)
    if invoice is None:
        raise HTTPException(status_code=404, detail="Invoice not found")
    invoice["download_url"] = storage.download_url(invoice_id, invoice["filename"])
    return invoice
