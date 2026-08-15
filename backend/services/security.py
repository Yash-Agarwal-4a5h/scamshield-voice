"""Small security helpers for outbound provider configuration."""

from urllib.parse import urlparse


LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}


def validate_provider_base_url(value: str) -> str:
    """Allow HTTPS providers and HTTP only for local development endpoints."""
    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Provider base URL must be an absolute HTTP(S) URL without embedded credentials.")
    if parsed.scheme == "http" and parsed.hostname not in LOCAL_HOSTS:
        raise ValueError("Provider base URL must use HTTPS unless it targets localhost.")
    return value.rstrip("/")
