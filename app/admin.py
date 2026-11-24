import os

from fastapi import APIRouter, BackgroundTasks, Depends

from . import db
from .auth import require_api_key
from .config import settings
from .pipeline import process_invoice

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_api_key)])


@router.post("/reprocess")
def reprocess(background: BackgroundTasks, status: str = "failed", limit: int = 500) -> dict:
    invoices = db.list_invoices(status=status, limit=limit)
    for inv in invoices:
        local_path = os.path.join(settings.upload_dir, inv["filename"])
        background.add_task(process_invoice, inv["id"], local_path)
    return {"queued": len(invoices)}


@router.get("/stats")
def stats() -> dict:
    return db.counts_by_status()
