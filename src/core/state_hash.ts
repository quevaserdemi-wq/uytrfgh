// src/core/state_hash.ts
import { sha256Utf8 } from '../verifier/hash/sha256.js';

export function computeStateHash(state: any): string {
  return sha256Utf8(JSON.stringify(state));
}