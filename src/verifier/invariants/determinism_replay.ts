// src/verifier/invariants/determinism_replay.ts
import { InvariantResult } from '../types.js';
import { evidenceHash } from '../hash/canonical_output.js';

export function invDeterminismReplay(outputs: any[]): InvariantResult {
  if (outputs.length < 2) {
    return { name: 'determinism-replay', holds: true, proof: 'Insufficient outputs for comparison' };
  }

  const first = evidenceHash(outputs[0]);
  const allSame = outputs.every(out => evidenceHash(out) === first);

  return {
    name: 'determinism-replay',
    holds: allSame,
    proof: allSame ? 'All outputs have same evidence hash' : 'Outputs differ',
    counterexample: allSame ? undefined : outputs
  };
}