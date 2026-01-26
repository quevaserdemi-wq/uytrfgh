from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional


@dataclass(frozen=True)
class CanonicalizationOptions:
    strict: Optional[bool] = None
    generate_evidence: Optional[bool] = None
    timeout_ms: Optional[int] = None


@dataclass(frozen=True)
class OperationContext:
    operation_id: Optional[str] = None
    request_id: Optional[str] = None


@dataclass(frozen=True)
class CanonicalizeRequest:
    data: Any
    options: Optional[CanonicalizationOptions] = None
    context: Optional[OperationContext] = None


@dataclass(frozen=True)
class CanonicalizeResponse:
    canonical_form: Any
    evidence: Dict[str, Any]
    metrics: Optional[Dict[str, Any]] = None
    warnings: Optional[List[str]] = None


@dataclass(frozen=True)
class ValidationRequest:
    data: Any
    validation_level: Optional[str] = None
    generate_evidence: Optional[bool] = None
    validation_context: Optional[Dict[str, Any]] = None


@dataclass(frozen=True)
class ValidationErrorDetail:
    type: str
    message: str
    path: str
    invariant_violated: str
    details: Optional[Dict[str, Any]] = None


@dataclass(frozen=True)
class ValidationSuccess:
    valid: bool
    evidence: Dict[str, Any]
    validation_hash: Optional[str] = None
    checked_invariants: Optional[List[str]] = None


@dataclass(frozen=True)
class ValidationFailure:
    valid: bool
    errors: List[ValidationErrorDetail]
    evidence: Dict[str, Any]


ValidationResult = ValidationSuccess | ValidationFailure
