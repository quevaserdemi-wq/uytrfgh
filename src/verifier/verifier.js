// src/verifier/verifier.ts
import { evidenceHash } from './hash/canonical_output.js';
import { invNoExternalWrites } from './invariants/no_external_writes.js';
import { invThetaSnapshotImmutability } from './invariants/theta_snapshot_immutability.js';
import { invCacheConservative } from './invariants/cache_consistency.js';
import { invDeterminismReplay } from './invariants/determinism_replay.js';
export class ΩInvariantVerifier {
    constructor(cfg) {
        this.cfg = cfg;
    }
    async verify(runtime, tracer, opts) {
        const runs = opts.replayRuns ?? this.cfg.replayRuns ?? 2;
        const outputs = [];
        const replayEvidence = [];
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
        const results = [];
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
    hashInput(input) {
        return evidenceHash(input);
    }
}
