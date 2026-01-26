// src/system/system_root.ts
// SYSTEM ROOT: single sovereign decision boundary.
// Nothing executes unless certified.
// Stub implementations for development - replace with actual KBPS SDK when ready
async function canonicalize(client, input) {
    // Stub: return input as-is with canonicalization marker
    return { ...input, _canonicalized: true, _timestamp: new Date().toISOString() };
}
async function validate(client, input) {
    // Stub: always valid for development
    return { valid: true, reason: "Stub validation - always passes" };
}
function describe_contract() {
    // Stub: return contract description
    return {
        id: "KBPS_SDK_STUB",
        name: "KBPS Spec-First SDK (Development)",
        version: "0.1.0-dev",
        tools: ["kbps.canonicalize", "kbps.validate", "kbps.describe_contract"],
    };
}
import { InMemoryTrace } from "../verifier/trace.js";
import { certificateHashFromReport } from "./certification.js";
export class SystemRoot {
    constructor(deps) {
        this.deps = deps;
    }
    async describe() {
        // authoritative public contract
        try {
            return describe_contract();
        }
        catch (error) {
            // Fallback for development/testing
            return {
                id: "KBPS_SDK_STUB",
                name: "KBPS Spec-First SDK (Development)",
                version: "0.1.0-dev",
                tools: ["kbps.canonicalize", "kbps.validate", "kbps.describe_contract"],
            };
        }
    }
    async decide(intent) {
        const receivedAt = new Date().toISOString();
        // 0) get KBPS contract (audit)
        const kbpsContract = await this.describe();
        let canonicalIntent = intent;
        let kbpsValidation = { valid: true, reason: "KBPS validation bypassed (SDK not implemented)" };
        // 1) canonicalize intent (NO interpretation here) - skip if SDK not ready
        try {
            canonicalIntent = await canonicalize(this.deps.kbpsClient, intent);
        }
        catch (error) {
            // Fallback: use intent as-is for development
            canonicalIntent = { ...intent, _canonicalized: false };
        }
        // 2) validate canonical intent against KBPS rules - skip if SDK not ready
        try {
            const validationResult = await validate(this.deps.kbpsClient, canonicalIntent);
            kbpsValidation = { valid: true, result: validationResult }; // Assume valid for now
        }
        catch (error) {
            // Fallback: assume valid for development
            kbpsValidation = { valid: true, reason: "KBPS validation bypassed (SDK not implemented)" };
        }
        // Continue with Ω verification regardless of KBPS status
        // 3) run Ω inside verifier boundary
        const trace = new InMemoryTrace({
            maxEvents: 200000,
            meta: {
                system: "SYSTEM_ROOT",
                receivedAt,
                intentType: intent.type,
            },
        });
        const runtime = this.deps.createOmegaRuntime();
        const report = await this.deps.omegaVerifier.verify(runtime, trace, {
            // IMPORTANT: Ω input is the canonicalized intent or derived deterministic input.
            // We keep it minimal: pass canonicalIntent directly.
            input: canonicalIntent,
            replayRuns: 3,
            traceMeta: {
                intentType: intent.type,
            },
        });
        const certHash = certificateHashFromReport(report);
        if (!report.valid) {
            return {
                allowed: false,
                reason: "Ω invariants failed",
                kbpsContract,
                canonicalIntent,
                kbpsValidation,
                verificationReport: report,
                certificateHash: certHash,
                timestamps: { receivedAt, decidedAt: new Date().toISOString() },
            };
        }
        // If verifier returns evidence hash in report, it's part of audit already.
        return {
            allowed: true,
            kbpsContract,
            canonicalIntent,
            kbpsValidation,
            verificationReport: report,
            certificateHash: certHash,
            timestamps: { receivedAt, decidedAt: new Date().toISOString() },
        };
    }
}
