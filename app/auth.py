from fastapi import Header, HTTPException

from .config import settings


def require_api_key(x_api_key: str = Header(default="")) -> str:
    allowed = [k.strip() for k in settings.api_keys.split(",")]
    if x_api_key not in allowed:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return x_api_key
