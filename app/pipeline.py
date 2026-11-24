import logging
import os

from . import db, erp, ocr
from .config import settings
from .thumbnails import make_thumbnail

log = logging.getLogger("invoice-ocr.pipeline")


def process_invoice(invoice_id: str, local_path: str) -> None:
    try:
        make_thumbnail(local_path)
        fields = ocr.analyze(local_path)
        status = "extracted"
        if fields.get("confidence", 0) >= settings.erp_confidence_threshold:
            status = "posted" if erp.push_invoice(invoice_id, fields) else "erp_failed"
        db.update_fields(invoice_id, fields, status)
    except Exception as exc:  # noqa: BLE001
        log.exception("Processing failed for %s", invoice_id)
        db.set_status(invoice_id, "failed", str(exc))
    else:
        for path in (local_path, os.path.splitext(local_path)[0] + ".thumb.png"):
            if os.path.exists(path):
                os.remove(path)
