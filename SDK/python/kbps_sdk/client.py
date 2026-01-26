from __future__ import annotations

from dataclasses import asdict, dataclass, is_dataclass
import json
import os
from typing import Any, Dict, Mapping, Optional
from urllib import error as urllib_error
from urllib import request as urllib_request

from .errors import HTTPError, SchemaMismatchError, TransportError
from .models import ValidationErrorDetail, ValidationFailure, ValidationResult, ValidationSuccess


@dataclass(frozen=True)
class KBPSClient:
    base_url: str
    api_key: Optional[str] = None
    timeout_s: float = 10.0
    user_agent: str = "kbps-sdk-python/0.1.0"

    @classmethod
    def from_env(cls) -> "KBPSClient":
        base_url = os.environ.get("KBPS_BASE_URL")
        if not base_url:
            raise ValueError("KBPS_BASE_URL is required to build a client.")
        api_key = os.environ.get("KBPS_API_KEY")
        timeout_s = float(os.environ.get("KBPS_TIMEOUT_S", "10"))
        return cls(base_url=base_url, api_key=api_key, timeout_s=timeout_s)

    def canonicalize(self, payload: Mapping[str, Any]) -> Dict[str, Any]:
        return self._request_json("/canonicalize", payload)

    def validate(self, payload: Mapping[str, Any]) -> ValidationResult:
        response = self._request_json("/validate", payload)
        valid = response.get("valid")
        if valid is True:
            return ValidationSuccess(
                valid=True,
                evidence=response.get("evidence", {}),
                validation_hash=response.get("validation_hash"),
                checked_invariants=response.get("checked_invariants"),
            )
        if valid is False:
            errors = [
                ValidationErrorDetail(
                    type=error_item.get("type", ""),
                    message=error_item.get("message", ""),
                    path=error_item.get("path", ""),
                    invariant_violated=error_item.get("invariant_violated", ""),
                    details=error_item.get("details"),
                )
                for error_item in response.get("errors", [])
            ]
            return ValidationFailure(valid=False, errors=errors, evidence=response.get("evidence", {}))
        raise SchemaMismatchError("Validation response missing 'valid' flag.", response)

    def _request_json(self, path: str, payload: Mapping[str, Any]) -> Dict[str, Any]:
        url = self.base_url.rstrip("/") + path
        body = json.dumps(self._normalize_payload(payload)).encode("utf-8")
        headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": self.user_agent,
        }
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        req = urllib_request.Request(url, data=body, headers=headers, method="POST")
        try:
            with urllib_request.urlopen(req, timeout=self.timeout_s) as resp:
                response_body = resp.read().decode("utf-8")
                if resp.status >= 400:
                    raise HTTPError(resp.status, resp.reason, response_body)
                if not response_body.strip():
                    return {}
                try:
                    return json.loads(response_body)
                except json.JSONDecodeError as exc:
                    raise SchemaMismatchError("Response is not valid JSON.") from exc
        except urllib_error.HTTPError as exc:
            body_text = exc.read().decode("utf-8") if exc.fp else None
            raise HTTPError(exc.code, exc.reason, body_text) from exc
        except urllib_error.URLError as exc:
            raise TransportError("Failed to reach KBPS service.", exc) from exc

    @staticmethod
    def _normalize_payload(payload: Mapping[str, Any]) -> Dict[str, Any]:
        if is_dataclass(payload):
            return asdict(payload)
        return dict(payload)
