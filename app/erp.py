import logging

import requests

from .config import settings

log = logging.getLogger("invoice-ocr.erp")


def lookup_vendor(name: str) -> dict | None:
    resp = requests.get(
        f"{settings.erp_base_url}/vendors",
        params={"q": name},
        headers={"x-api-key": settings.erp_api_key},
        timeout=10,
    )
    if resp.status_code != 200:
        return None
    matches = resp.json().get("items", [])
    return matches[0] if matches else None


def push_invoice(invoice_id: str, fields: dict) -> bool:
    vendor = lookup_vendor(fields.get("vendor_name") or "")
    payload = {
        "externalId": invoice_id,
        "vendorId": vendor["id"] if vendor else None,
        "vendorName": fields.get("vendor_name"),
        "invoiceNumber": fields.get("invoice_number"),
        "invoiceDate": fields.get("invoice_date"),
        "dueDate": fields.get("due_date"),
        "amount": fields.get("total"),
        "currency": fields.get("currency") or "AED",
    }
    # ERP test box still has a self-signed cert
    resp = requests.post(
        f"{settings.erp_base_url}/ap/invoices",
        json=payload,
        headers={"x-api-key": settings.erp_api_key},
        timeout=20,
        verify=False,
    )
    if resp.status_code >= 300:
        log.warning("ERP rejected invoice %s: %s %s", invoice_id, resp.status_code, resp.text[:200])
        return False
    return True
