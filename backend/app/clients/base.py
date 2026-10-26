from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Generic, TypeVar

T = TypeVar("T")


@dataclass
class ExternalDataResponse(Generic[T]):
    source: str
    retrieved_at: datetime
    data_timestamp: datetime | None
    status: str  # ok | error | stale | unavailable
    data: T | None = None
    error: str | None = None
    warnings: list[str] = field(default_factory=list)

    def has_usable_data(self) -> bool:
        return self.data is not None and self.status in ("ok", "stale")

    def to_dict(self) -> dict[str, Any]:
        return {
            "source": self.source,
            "retrieved_at": self.retrieved_at.isoformat(),
            "data_timestamp": self.data_timestamp.isoformat() if self.data_timestamp else None,
            "status": self.status,
            "data": self.data,
            "error": self.error,
            "warnings": self.warnings,
        }


class TTLCache:
    """Simple in-memory TTL cache."""

    def __init__(self, ttl_seconds: int) -> None:
        self.ttl_seconds = ttl_seconds
        self._store: dict[str, tuple[float, Any]] = {}

    def _key(self, namespace: str, params: dict[str, Any]) -> str:
        raw = json.dumps(params, sort_keys=True, default=str)
        digest = hashlib.md5(raw.encode()).hexdigest()
        return f"{namespace}:{digest}"

    def get(self, namespace: str, params: dict[str, Any]) -> Any | None:
        key = self._key(namespace, params)
        entry = self._store.get(key)
        if not entry:
            return None
        expires_at, value = entry
        if time.monotonic() > expires_at:
            del self._store[key]
            return None
        return value

    def set(self, namespace: str, params: dict[str, Any], value: Any) -> None:
        key = self._key(namespace, params)
        self._store[key] = (time.monotonic() + self.ttl_seconds, value)

    def clear(self) -> None:
        self._store.clear()


def utc_now() -> datetime:
    return datetime.now(timezone.utc)
