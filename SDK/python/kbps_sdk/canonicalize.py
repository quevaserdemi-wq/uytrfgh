from typing import Any, Dict, Mapping, Optional

from .client import KBPSClient


def canonicalize(
    payload: Mapping[str, Any],
    *,
    client: Optional[KBPSClient] = None,
) -> Dict[str, Any]:
    resolved_client = client or KBPSClient.from_env()
    return resolved_client.canonicalize(payload)
