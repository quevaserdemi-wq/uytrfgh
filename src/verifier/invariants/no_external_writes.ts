// src/verifier/invariants/no_external_writes.ts
import { InvariantResult } from '../types.js';

export function invNoExternalWrites(trace: any): InvariantResult {
  // Check for external writes in trace
  const externalWrites = trace.events.filter((e: any) => e.type === 'external_write');
  return {
    name: 'no-external-writes',
    holds: externalWrites.length === 0,
    proof: externalWrites.length === 0 ? 'No external writes detected' : `${externalWrites.length} external writes found`
  };
}