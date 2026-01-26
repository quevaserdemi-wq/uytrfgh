// src/verifier/invariants/theta_snapshot_immutability.ts
import { InvariantResult } from '../types.js';

export function invThetaSnapshotImmutability(trace: any): InvariantResult {
  // Check theta snapshot immutability
  const snapshots = trace.events.filter((e: any) => e.type === 'theta_snapshot');
  const uses = trace.events.filter((e: any) => e.type === 'theta_used');

  if (snapshots.length === 0) {
    return { name: 'theta-snapshot-immutability', holds: true, proof: 'No theta snapshots' };
  }

  const snapshotHash = snapshots[0]?.data?.thetaHash;
  const useHash = uses[0]?.data?.thetaHash;

  return {
    name: 'theta-snapshot-immutability',
    holds: snapshotHash === useHash,
    proof: snapshotHash === useHash ? 'Theta hash matches' : 'Theta hash mismatch'
  };
}