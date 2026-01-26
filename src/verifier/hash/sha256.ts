// src/verifier/hash/sha256.ts
import crypto from 'crypto';

export function sha256Utf8(s: string): string {
  return crypto.createHash('sha256').update(s, 'utf8').digest('hex');
}

export function sha256Bytes(bytes: Uint8Array): string {
  return crypto.createHash('sha256').update(Buffer.from(bytes)).digest('hex');
}

// Alias para compatibilidad
export const sha256 = sha256Utf8;