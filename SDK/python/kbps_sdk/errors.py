from __future__ import annotations

from typing import Any, Dict, Optional


class KBPSError(RuntimeError):
    """Base error for KBPS SDK."""


class HTTPError(KBPSError):
    def __init__(self, status_code: int, message: str, body: Optional[str] = None) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.body = body

    def __str__(self) -> str:
        return f"HTTP {self.status_code}: {self.args[0]}"


class TransportError(KBPSError):
    def __init__(self, message: str, cause: Optional[BaseException] = None) -> None:
        super().__init__(message)
        self.cause = cause


class SchemaMismatchError(KBPSError):
    def __init__(self, message: str, payload: Optional[Dict[str, Any]] = None) -> None:
        super().__init__(message)
        self.payload = payload


class ValidationFailureError(KBPSError):
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None) -> None:
        super().__init__(message)
        self.details = details
