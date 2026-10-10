import pyodbc

from .config import settings


def _conn():
    return pyodbc.connect(settings.sql_connection_string, timeout=10)


def insert_invoice(invoice_id: str, filename: str, blob_url: str, vendor_hint: str | None) -> None:
    with _conn() as conn:
        conn.execute(
            "INSERT INTO invoices (id, filename, blob_url, vendor_hint, status) VALUES (?, ?, ?, ?, 'queued')",
            invoice_id, filename, blob_url, vendor_hint,
        )


def update_fields(invoice_id: str, fields: dict, status: str) -> None:
    with _conn() as conn:
        conn.execute(
            """UPDATE invoices
                  SET vendor_name = ?, invoice_number = ?, invoice_date = ?, due_date = ?,
                      total = ?, tax = ?, currency = ?, payment_details = ?, confidence = ?,
                      status = ?, processed_at = SYSUTCDATETIME()
                WHERE id = ?""",
            fields.get("vendor_name"), fields.get("invoice_number"), fields.get("invoice_date"),
            fields.get("due_date"), fields.get("total"), fields.get("tax"), fields.get("currency"),
            fields.get("payment_details"), fields.get("confidence"), status, invoice_id,
        )


def set_status(invoice_id: str, status: str, error: str | None = None) -> None:
    with _conn() as conn:
        conn.execute("UPDATE invoices SET status = ?, error = ? WHERE id = ?", status, error, invoice_id)


def get_invoice(invoice_id: str) -> dict | None:
    with _conn() as conn:
        cur = conn.execute("SELECT * FROM invoices WHERE id = ?", invoice_id)
        row = cur.fetchone()
        if row is None:
            return None
        cols = [c[0] for c in cur.description]
        return dict(zip(cols, row))


def list_invoices(status: str | None = None, limit: int = 100) -> list[dict]:
    with _conn() as conn:
        if status:
            cur = conn.execute(
                "SELECT TOP (?) * FROM invoices WHERE status = ? ORDER BY created_at DESC", limit, status
            )
        else:
            cur = conn.execute("SELECT TOP (?) * FROM invoices ORDER BY created_at DESC", limit)
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchall()]


def counts_by_status() -> dict:
    with _conn() as conn:
        rows = conn.execute("SELECT status, COUNT(*) FROM invoices GROUP BY status").fetchall()
        return {r[0]: r[1] for r in rows}
