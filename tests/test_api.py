from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_upload_requires_api_key():
    resp = client.post("/invoices", files={"file": ("a.pdf", b"%PDF-1.4", "application/pdf")})
    assert resp.status_code == 401


@patch("app.main.db.insert_invoice")
@patch("app.main.storage.upload", return_value="https://example/blob")
@patch("app.main.process_invoice")
def test_upload_queues_invoice(_process, _upload, _insert):
    resp = client.post(
        "/invoices",
        files={"file": ("invoice-001.pdf", b"%PDF-1.4", "application/pdf")},
        headers={"X-API-Key": "test-key"},
    )
    assert resp.status_code == 202
    assert resp.json()["status"] == "queued"


def test_admin_requires_api_key():
    assert client.post("/admin/reprocess").status_code == 401
