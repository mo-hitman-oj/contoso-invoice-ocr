import logging

from azure.ai.formrecognizer import DocumentAnalysisClient
from azure.core.credentials import AzureKeyCredential

from .config import settings

log = logging.getLogger("invoice-ocr.ocr")

FIELDS = {
    "VendorName": "vendor_name",
    "InvoiceId": "invoice_number",
    "InvoiceDate": "invoice_date",
    "DueDate": "due_date",
    "InvoiceTotal": "total",
    "TotalTax": "tax",
    "PaymentDetails": "payment_details",
}


def _client() -> DocumentAnalysisClient:
    return DocumentAnalysisClient(settings.docintel_endpoint, AzureKeyCredential(settings.docintel_key))


def analyze(path: str) -> dict:
    with open(path, "rb") as fh:
        poller = _client().begin_analyze_document("prebuilt-invoice", document=fh)
    result = poller.result()
    if not result.documents:
        return {"confidence": 0.0}

    doc = result.documents[0]
    out = {"confidence": doc.confidence}
    for source, target in FIELDS.items():
        field = doc.fields.get(source)
        if field is None:
            continue
        value = field.value
        if hasattr(value, "amount"):  # CurrencyValue
            out["currency"] = value.currency_code or value.symbol
            value = value.amount
        out[target] = str(value) if value is not None else None
    log.info("OCR done for %s: confidence=%.2f fields=%s", path, out["confidence"], sorted(out))
    return out
