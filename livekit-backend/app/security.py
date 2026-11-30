import secrets

from fastapi import Header, HTTPException

from app.config import settings


def require_agent_key(x_api_key: str = Header(...)) -> None:
    if not secrets.compare_digest(x_api_key, settings.agent_api_key):
        raise HTTPException(status_code=401, detail="Invalid API key")
