// src/verifier/hash/canonical_output.ts
import { sha256Utf8 } from './sha256.js';

export function normalizeForEvidence(x: any): any {
  if (x == null) return x;

  // Typed arrays / ArrayBuffer views
  if (ArrayBuffer.isView(x)) return Array.from(x as any);

  if (Array.isArray(x)) return x.map(normalizeForEvidence);

  if (typeof x === 'object') {
    const out: Record<string, any> = {};
    const keys = Object.keys(x).sort();
    for (const k of keys) {
      // Campos no deterministas o ruidosos para evidence
      if (k === 'executionId') continue;
      if (k === 'processingTime' || k === 'processingTimeMs') continue;
      if (k === 'timestamp' && typeof x[k] === 'number') continue;
      out[k] = normalizeForEvidence(x[k]);
    }
    return out;
  }

  return x;
}

export function stableJsonForEvidence(x: any): string {
  return JSON.stringify(normalizeForEvidence(x));
}

export function evidenceHash(x: any): string {
  return sha256Utf8(stableJsonForEvidence(x));
}