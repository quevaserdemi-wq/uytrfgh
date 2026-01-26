// src/verifier/hash/canonical_float.ts
export function canonicalFloat(x: number): number {
  // Handle NaN, Infinity, -Infinity
  if (isNaN(x)) return 0;
  if (!isFinite(x)) return x > 0 ? Number.MAX_VALUE : -Number.MAX_VALUE;
  return x;
}