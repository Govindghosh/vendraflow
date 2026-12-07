import contextvars
import json
import logging
import re
from datetime import UTC, datetime
from typing import Any

request_id_ctx: contextvars.ContextVar[str] = contextvars.ContextVar("request_id", default="-")

SENSITIVE_KEYS = frozenset(
    {
        "authorization",
        "password",
        "password_hash",
        "secret",
        "jwt_secret",
        "jwt_secret_key",
        "jwt_refresh_secret",
        "api_key",
        "gemini_api_key",
        "token",
        "access_token",
        "refresh_token",
        "raw_text",
        "document_body",
        "document_content",
        "prompt_body",
    }
)

BEARER_RE = re.compile(r"Bearer\s+[A-Za-z0-9\-._~+/]+=*", re.IGNORECASE)
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def redact_value(key: str, value: Any) -> Any:
    """Redact sensitive keys, bearer tokens, and raw document bodies from logs."""
    normalized = key.lower().strip()
    if normalized in SENSITIVE_KEYS:
        return "[REDACTED]"
    if isinstance(value, dict):
        return {k: redact_value(str(k), v) for k, v in value.items()}
    if isinstance(value, list):
        return [redact_value(key, item) for item in value]
    if isinstance(value, str):
        cleaned = BEARER_RE.sub("Bearer [REDACTED]", value)
        cleaned = EMAIL_RE.sub("[EMAIL_REDACTED]", cleaned)
        return cleaned
    return value


class RedactingJsonFormatter(logging.Formatter):
    """Formats structured JSON log records with automatic secret redaction."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "request_id": request_id_ctx.get(),
            "message": redact_value("message", record.getMessage()),
        }
        extra_data = getattr(record, "extra_data", None)
        if isinstance(extra_data, dict):
            payload["context"] = redact_value("context", extra_data)
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, default=str)


def configure_logging() -> None:
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    handler = logging.StreamHandler()
    handler.setFormatter(RedactingJsonFormatter())
    root_logger.handlers.clear()
    root_logger.addHandler(handler)


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
