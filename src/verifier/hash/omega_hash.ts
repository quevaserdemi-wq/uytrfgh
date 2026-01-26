// src/verifier/hash/omega_hash.ts
import { sha256Utf8 } from './sha256.js';

export function omegaHash(data: any): string {
  return sha256Utf8(JSON.stringify(data));
}