import logging

from azure.storage.blob import BlobServiceClient, ContentSettings

from .config import settings

log = logging.getLogger("invoice-ocr.storage")

_service = None


def _client() -> BlobServiceClient:
    global _service
    if _service is None:
        _service = BlobServiceClient(account_url=settings.blob_account_url, credential=settings.blob_sas_token)
    return _service


def blob_name(invoice_id: str, filename: str) -> str:
    return f"{invoice_id}/{filename}"


def upload(invoice_id: str, filename: str, data: bytes, content_type: str | None) -> str:
    blob = _client().get_blob_client(settings.blob_container, blob_name(invoice_id, filename))
    blob.upload_blob(data, overwrite=True, content_settings=ContentSettings(content_type=content_type))
    log.info("Uploaded invoice %s to container %s", invoice_id, settings.blob_container)
    return blob_name(invoice_id, filename)


def download_url(invoice_id: str, filename: str) -> str:
    base = f"{settings.blob_account_url}/{settings.blob_container}/{blob_name(invoice_id, filename)}"
    return f"{base}?{settings.blob_sas_token}"


def download(invoice_id: str, filename: str) -> bytes:
    blob = _client().get_blob_client(settings.blob_container, blob_name(invoice_id, filename))
    return blob.download_blob().readall()
