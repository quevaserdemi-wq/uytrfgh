// src/verifier/verifier.ts
import { evidenceHash } from './hash/canonical_output.js';
import { VerifierConfig, VerificationReport, InvariantResult, VerifiableRuntime, VerifyOptions } from './types.js';
import { InMemoryTrace } from './trace.js';
import { invNoExternalWrites } from './invariants/no_external_writes.js';
import { invThetaSnapshotImmutability } from './invariants/theta_snapshot_immutability.js';
import { invCacheConservative } from './invariants/cache_consistency.js';
import { invDeterminismReplay } from './invariants/determinism_replay.js';

export class ΩInvariantVerifier<In, Out> {
  constructor(private cfg: VerifierConfig) {}

  async verify(
    runtime: VerifiableRuntime<In, Out>,
    tracer: InMemoryTrace,
    opts: VerifyOptions<In>
  ): Promise<VerificationReport> {
    const runs = opts.replayRuns ?? this.cfg.replayRuns ?? 2;
    const outputs: Out[] = [];
    const replayEvidence: Array<{ run: number; outputEvidenceHash: string }> = [];

    // Ejecutar múltiples veces para verificar determinismo
    for (let i = 0; i < runs; i++) {
      const out = await runtime.process(opts.input);
      outputs.push(out);
      replayEvidence.push({
        run: i,
        outputEvidenceHash: evidenceHash(out)
      });

      // Pequeña pausa entre ejecuciones
      if (i < runs - 1) {
        await new Promise(resolve => setTimeout(resolve, 10));
      }
    }

    // Verificar invariantes...
    const results: InvariantResult[] = [];
    results.push(invNoExternalWrites(tracer.trace));
    results.push(invThetaSnapshotImmutability(tracer.trace));
    results.push(invCacheConservative(tracer.trace));
    results.push(invDeterminismReplay(outputs));

    const valid = results.every(r => r.holds);

    // Evidence hash "global": si es determinista, todos iguales
    const outputEvidenceHash = replayEvidence[0]?.outputEvidenceHash;

    return {
      system: "Ω-Core",
      version: this.cfg.version,
      timestamp: new Date().toISOString(),
      traceId: tracer.trace.traceId,
      valid,
      results,
      outputEvidenceHash,
      replayEvidence,
      metadata: {
        replayRuns: runs,
        totalEvents: tracer.trace.events.length,
        inputHash: this.hashInput(opts.input)
      }
    };
  }

  private hashInput(input: In): string {
    return evidenceHash(input);
  }
}