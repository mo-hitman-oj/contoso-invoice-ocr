# Contoso Invoice OCR

> **Fictional sample application.** This repository is a sample built for software-assurance demos. It contains
> **intentional security, privacy and quality flaws** and is **not for production use**. Contoso is a fictional
> company; all people, emails and data in this repository are invented. Any resemblance to real people or
> companies is coincidental.

A small FastAPI microservice that reads supplier invoices for Contoso Finance. Upload a PDF or image, and the
service extracts vendor, invoice number, dates, totals and bank details with Azure AI Document Intelligence,
stores the original in Azure Blob Storage and the fields in Azure SQL, then pushes high-confidence invoices to
the ERP accounts-payable queue.

Built by the Finance Automation squad with **GitHub Copilot** and **MAI Code 2** ("vibe-coded in a week").

## Features

- `POST /invoices`: upload an invoice (**PDF, PNG or JPEG only, up to 10 MB**).
- Field extraction with the Document Intelligence `prebuilt-invoice` model.
- Originals stored in Azure Blob Storage; download links are short-lived SAS URLs.
- Extracted fields stored in Azure SQL; confident invoices (≥ 0.8) are pushed to the ERP automatically.
- **All endpoints require an API key** (`X-API-Key`).
- **Invoices are deleted after 30 days** (blob and database), in line with the Finance data-retention policy.
- All Azure resources run in **UAE North**.
- Runs as a container on Azure Container Apps.

## Endpoints

| Method | Path                 | Purpose                                  |
|--------|----------------------|------------------------------------------|
| GET    | `/health`            | Liveness                                 |
| POST   | `/invoices`          | Upload an invoice                        |
| GET    | `/invoices`          | List invoices (`?status=`)               |
| GET    | `/invoices/{id}`     | Invoice fields + download link           |
| POST   | `/admin/reprocess`   | Re-run OCR for failed invoices           |
| GET    | `/admin/stats`       | Counts by status                         |

## Running locally

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
cp .env.example .env
uvicorn app.main:app --reload
```

```bash
docker build -t contoso-invoice-ocr .
docker run -p 8000:8000 --env-file .env contoso-invoice-ocr
```

## Tests

```bash
pytest
```
