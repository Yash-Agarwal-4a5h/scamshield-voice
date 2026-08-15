"""Environment-based configuration without loading or exposing secrets."""

import os
from dataclasses import dataclass
from urllib.parse import urlparse


@dataclass(frozen=True)
class Settings:
    app_env: str
    frontend_origins: list[str]
    log_level: str
    conversation_ttl_seconds: int
    realtime_model: str


def _validated_frontend_origins(raw_origins: str) -> list[str]:
    origins = [origin.strip() for origin in raw_origins.split(",") if origin.strip()]
    if not origins:
        raise ValueError("At least one frontend origin must be configured.")
    for origin in origins:
        parsed = urlparse(origin)
        if origin == "*" or parsed.scheme not in {"http", "https"} or not parsed.netloc or parsed.username or parsed.password:
            raise ValueError("FRONTEND_ORIGINS must contain explicit HTTP(S) origins without embedded credentials.")
    return origins


def get_settings() -> Settings:
    origins = os.getenv("FRONTEND_ORIGINS", os.getenv("FRONTEND_ORIGIN", "http://localhost:5173"))
    return Settings(
        app_env=os.getenv("APP_ENV", "development"),
        frontend_origins=_validated_frontend_origins(origins),
        log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
        conversation_ttl_seconds=max(60, min(int(os.getenv("CONVERSATION_TTL_SECONDS", "900")), 86_400)),
        realtime_model=os.getenv("REALTIME_MODEL", "gpt-realtime"),
    )
