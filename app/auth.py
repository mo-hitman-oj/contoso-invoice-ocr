import hmac

from fastapi import Header, HTTPException

from .config import settings


def require_api_key(x_api_key: str = Header(default="")) -> str:
    allowed = [k.strip() for k in settings.api_keys.split(",") if k.strip()]
    if not allowed or not any(hmac.compare_digest(x_api_key, k) for k in allowed):
        raise HTTPException(status_code=401, detail="Invalid API key")
    return x_api_key
