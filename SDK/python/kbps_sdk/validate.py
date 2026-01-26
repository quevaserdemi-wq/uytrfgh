from typing import Any, Mapping, Optional

from .client import KBPSClient
from .models import ValidationResult


def validate(
    payload: Mapping[str, Any],
    *,
    client: Optional[KBPSClient] = None,
) -> ValidationResult:
    resolved_client = client or KBPSClient.from_env()
    return resolved_client.validate(payload)
