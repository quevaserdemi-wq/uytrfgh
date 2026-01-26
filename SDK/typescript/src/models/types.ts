export type CanonicalizationOptions = {
  strict?: boolean;
  generate_evidence?: boolean;
  timeout_ms?: number;
};

export type OperationContext = {
  operation_id?: string;
  request_id?: string;
};

export type CanonicalizeRequest = {
  data: unknown;
  options?: CanonicalizationOptions;
  context?: OperationContext;
};

export type CanonicalizeResponse = {
  canonical_form: unknown;
  evidence: Record<string, unknown>;
  metrics?: Record<string, unknown>;
  warnings?: string[];
};

export type ValidationRequest = {
  data: unknown;
  validation_level?: "full";
  generate_evidence?: boolean;
  validation_context?: Record<string, unknown>;
};

export type ValidationErrorDetail = {
  type:
    | "DomainViolation"
    | "SizeLimitExceeded"
    | "CycleDetected"
    | "ReservedPrefix"
    | "PolicyAObject"
    | "TypeViolation";
  message: string;
  path: string;
  invariant_violated: string;
  details?: Record<string, unknown>;
};

export type ValidationSuccess = {
  valid: true;
  evidence: Record<string, unknown>;
  validation_hash?: string;
  checked_invariants?: string[];
};

export type ValidationFailure = {
  valid: false;
  errors: ValidationErrorDetail[];
  evidence: Record<string, unknown>;
};

export type ValidationResult = ValidationSuccess | ValidationFailure;
