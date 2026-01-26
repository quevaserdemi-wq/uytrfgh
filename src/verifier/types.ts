// src/verifier/types.ts
export interface VerificationReport {
  system: 'Ω-Core';
  timestamp: string;
  version: string;
  valid: boolean;
  results: InvariantResult[];

  // Evidence hash canónico del output (normalizado)
  outputEvidenceHash?: string;

  // Evidence por corrida (para debugging de drift)
  replayEvidence?: Array<{
    run: number;
    outputEvidenceHash: string;
  }>;

  metadata?: Record<string, unknown>;
  traceId?: string;
}

export interface InvariantResult {
  name: string;
  holds: boolean;
  proof?: string;
  counterexample?: any;
}

export interface VerifiableRuntime<In, Out> {
  process(input: In): Promise<Out>;
}

export interface VerifyOptions<In> {
  input: In;
  replayRuns?: number;
  traceMeta?: Record<string, any>;
}

export interface VerifierConfig {
  version: string;
  replayRuns?: number;
  forbidExternalWrites?: boolean;
  maxTraceEvents?: number;
}