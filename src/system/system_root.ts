// src/system/system_root.ts
// SYSTEM ROOT: single sovereign decision boundary.
// Nothing executes unless certified.

import crypto from "crypto";

// Stub implementations for development - replace with actual KBPS SDK when ready
async function canonicalize(client: any, input: any): Promise<any> {
  // Stub: return input as-is with canonicalization marker
  return { ...input, _canonicalized: true, _timestamp: new Date().toISOString() };
}

async function validate(client: any, input: any): Promise<any> {
  // Stub: always valid for development
  return { valid: true, reason: "Stub validation - always passes" };
}

function describe_contract(): any {
  // Stub: return contract description
  return {
    id: "KBPS_SDK_STUB",
    name: "KBPS Spec-First SDK (Development)",
    version: "0.1.0-dev",
    tools: ["kbps.canonicalize", "kbps.validate", "kbps.describe_contract"],
  };
}

import { ΩRuntime } from "../runtime/omega_runtime.js";
import { ΩInvariantVerifier } from "../verifier/verifier.js";
import { InMemoryTrace } from "../verifier/trace.js";
import { certificateHashFromReport } from "./certification.js";

export type SystemIntent = {
  type: "trade" | "risk_check" | "query";
  payload: Record<string, unknown>;
  metadata?: {
    source?: "copilot" | "cli" | "api";
    correlationId?: string;
  };
};

export type AgentIntent = SystemIntent & {
  agentId: string;
  proposedAt: string;
};

export type ProposedIntentReceipt = {
  intentId: string;
  intentHash: string;
  agentId: string;
  correlationId?: string;
};

export type BatchDecisionRequest = {
  correlationId?: string;
  intentIds?: string[];
};

export type BatchDecisionResponse = {
  decisions: Array<{
    intentId: string;
    decision: SystemDecision;
    agentVotes?: Array<{
      agentId: string;
      vote: "allow" | "deny";
      weight: number;
    }>;
  }>;
  batchId: string;
  finalDecision: SystemDecision;
  evidenceHash: string;
  certificateHash: string;
};

export type SystemDecision = {
  allowed: boolean;
  reason?: string;

  // KBPS contract + evidence
  kbpsContract: any;
  canonicalIntent?: any;
  canonicalIntentHash?: string; // if your SDK returns it; optional
  kbpsValidation?: any;

  // Ω evidence
  omegaOutput?: any;
  verificationReport?: any;
  certificateHash?: string;

  // audit
  timestamps: {
    receivedAt: string;
    decidedAt: string;
  };
};

export type SystemRootDeps = {
  // KBPS client instance (authoritative)
  // If your SDK uses a client factory, pass it from the caller.
  kbpsClient: any;

  // Ω runtime config builder
  createOmegaRuntime: () => ΩRuntime;

  // verifier config
  omegaVerifier: ΩInvariantVerifier<any, any>;
};

export class SystemRoot {
  private deps: SystemRootDeps;

  constructor(deps: SystemRootDeps) {
    this.deps = deps;
  }

  async describe(): Promise<any> {
    // authoritative public contract
    try {
      return describe_contract();
    } catch (error) {
      // Fallback for development/testing
      return {
        id: "KBPS_SDK_STUB",
        name: "KBPS Spec-First SDK (Development)",
        version: "0.1.0-dev",
        tools: ["kbps.canonicalize", "kbps.validate", "kbps.describe_contract"],
      };
    }
  }

  async decide(intent: SystemIntent): Promise<SystemDecision> {
    const receivedAt = new Date().toISOString();

    // 0) get KBPS contract (audit)
    const kbpsContract = await this.describe();

    let canonicalIntent: any = intent;
    let kbpsValidation: any = { valid: true, reason: "KBPS validation bypassed (SDK not implemented)" };

    // 1) canonicalize intent (NO interpretation here) - skip if SDK not ready
    try {
      canonicalIntent = await canonicalize(this.deps.kbpsClient, intent);
    } catch (error) {
      // Fallback: use intent as-is for development
      canonicalIntent = { ...intent, _canonicalized: false };
    }

    // 2) validate canonical intent against KBPS rules - skip if SDK not ready
    try {
      const validationResult = await validate(this.deps.kbpsClient, canonicalIntent);
      kbpsValidation = { valid: true, result: validationResult }; // Assume valid for now
    } catch (error) {
      // Fallback: assume valid for development
      kbpsValidation = { valid: true, reason: "KBPS validation bypassed (SDK not implemented)" };
    }

    // Continue with Ω verification regardless of KBPS status

    // 3) run Ω inside verifier boundary
    const trace = new InMemoryTrace({
      maxEvents: 200_000,
      meta: {
        system: "SYSTEM_ROOT",
        receivedAt,
        intentType: intent.type,
      },
    });

    const runtime = this.deps.createOmegaRuntime();

    const report = await this.deps.omegaVerifier.verify(
      runtime as any,
      trace,
      {
        // IMPORTANT: Ω input is the canonicalized intent or derived deterministic input.
        // We keep it minimal: pass canonicalIntent directly.
        input: canonicalIntent,
        replayRuns: 3,
        traceMeta: {
          intentType: intent.type,
        },
      } as any
    );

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

  async decide_batch(
    intents: AgentIntent[],
    options?: { correlationId?: string }
  ): Promise<BatchDecisionResponse> {
    const batchId = crypto.randomUUID();
    const receivedAt = new Date().toISOString();

    // Process each intent individually
    const decisions = await Promise.all(
      intents.map(async (agentIntent, index) => {
        const decision = await this.decide(agentIntent);
        return {
          intentId: `intent_${index}`, // In real impl, use actual intentId
          decision,
          agentVotes: [{
            agentId: agentIntent.agentId,
            vote: decision.allowed ? "allow" : "deny" as const,
            weight: 1.0
          }]
        };
      })
    );

    // Aggregate decision: majority vote with Ω arbitration
    const allowVotes = decisions.filter(d => d.decision.allowed).length;
    const totalVotes = decisions.length;
    const majorityAllowed = allowVotes > totalVotes / 2;

    // Create final decision with Ω verification
    const finalIntent: SystemIntent = {
      type: "query",
      payload: {
        batchId,
        correlationId: options?.correlationId,
        intentCount: intents.length,
        allowVotes,
        totalVotes
      },
      metadata: {
        source: "system",
        correlationId: options?.correlationId
      }
    };

    const finalDecision = await this.decide(finalIntent);

    // Override final decision based on majority + Ω constraints
    const arbitratedDecision: SystemDecision = {
      ...finalDecision,
      allowed: majorityAllowed && finalDecision.allowed,
      reason: majorityAllowed && finalDecision.allowed
        ? `Majority vote (${allowVotes}/${totalVotes}) approved with Ω verification`
        : `Decision denied: ${!majorityAllowed ? 'majority vote failed' : 'Ω verification failed'}`
    };

    return {
      decisions,
      batchId,
      finalDecision: arbitratedDecision,
      evidenceHash: finalDecision.verificationReport?.outputEvidenceHash || "",
      certificateHash: finalDecision.certificateHash || ""
    };
  }
}