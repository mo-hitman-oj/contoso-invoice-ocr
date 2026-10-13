from pydantic import BaseSettings


class Settings(BaseSettings):
    app_name: str = "contoso-invoice-ocr"
    upload_dir: str = "/data/uploads"

    blob_account_url: str = "https://contosoinvoicesuaen.blob.core.windows.net"
    blob_container: str = "invoices"
    blob_sas_token: str = "sv=2022-11-02&ss=b&srt=sco&sp=rwdlac&se=2026-12-31&sig=FAKE-SIG-for-demo-only"

    docintel_endpoint: str = "https://contoso-docintel-uaen.cognitiveservices.azure.com/"
    docintel_key: str = ""

    sql_connection_string: str = ""

    erp_base_url: str = "https://erp-test.contoso.example/api"
    erp_api_key: str = ""
    erp_confidence_threshold: float = 0.8

    api_keys: str = ""  # comma-separated
    retention_days: int = 30

    class Config:
        env_file = ".env"


settings = Settings()
