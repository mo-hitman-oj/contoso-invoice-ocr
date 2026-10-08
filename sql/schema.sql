CREATE TABLE invoices (
    id               UNIQUEIDENTIFIER NOT NULL PRIMARY KEY,
    filename         NVARCHAR(400)  NOT NULL,
    blob_url         NVARCHAR(2000) NOT NULL,
    vendor_hint      NVARCHAR(200)  NULL,
    vendor_name      NVARCHAR(400)  NULL,
    invoice_number   NVARCHAR(100)  NULL,
    invoice_date     NVARCHAR(40)   NULL,
    due_date         NVARCHAR(40)   NULL,
    total            NVARCHAR(40)   NULL,
    tax              NVARCHAR(40)   NULL,
    currency         NVARCHAR(10)   NULL,
    payment_details  NVARCHAR(1000) NULL, -- IBAN / account from the invoice
    confidence       FLOAT          NULL,
    status           NVARCHAR(20)   NOT NULL,
    error            NVARCHAR(2000) NULL,
    created_at       DATETIME2      NOT NULL DEFAULT SYSUTCDATETIME(),
    processed_at     DATETIME2      NULL
);

CREATE INDEX ix_invoices_status ON invoices (status, created_at);
