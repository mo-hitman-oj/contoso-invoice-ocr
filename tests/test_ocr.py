from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from app import ocr


def _field(value):
    return SimpleNamespace(value=value)


@patch("app.ocr._client")
def test_analyze_maps_fields(mock_client, tmp_path):
    doc = SimpleNamespace(
        confidence=0.93,
        fields={
            "VendorName": _field("Fabrikam Trading LLC"),
            "InvoiceId": _field("INV-2026-0042"),
            "InvoiceTotal": _field(SimpleNamespace(amount=1050.0, currency_code="AED", symbol="AED")),
        },
    )
    poller = MagicMock()
    poller.result.return_value = SimpleNamespace(documents=[doc])
    mock_client.return_value.begin_analyze_document.return_value = poller

    sample = tmp_path / "inv.pdf"
    sample.write_bytes(b"%PDF-1.4")
    out = ocr.analyze(str(sample))

    assert out["vendor_name"] == "Fabrikam Trading LLC"
    assert out["total"] == "1050.0"
    assert out["currency"] == "AED"
