// src/execution/trade_executor.ts
import type { SystemDecision } from "../system/system_root.js";
import { DecisionJournal } from "../system/decision_journal.js";

export type OrderRequest = {
  venue: string;
  symbol: string;
  side: "buy" | "sell";
  qty: number;
  price?: number;
  type: "market" | "limit";
};

export class TradeExecutor {
  private journal: DecisionJournal;

  constructor(journal?: DecisionJournal) {
    this.journal = journal || new DecisionJournal();
  }

  async execute(decision: SystemDecision, order: OrderRequest): Promise<{ ok: boolean; details: any }> {
    // Log all decisions to the journal
    this.journal.append(decision);

    if (!decision.allowed) {
      return { ok: false, details: { reason: "Decision not allowed", decision } };
    }

    // Hard rule: execution must carry evidence
    const evidence = {
      certificateHash: decision.certificateHash,
      verification: {
        valid: decision.verificationReport?.valid,
        outputEvidenceHash: decision.verificationReport?.outputEvidenceHash,
      },
      canonicalIntent: decision.canonicalIntent,
    };

    // --- PAPER TRADING EXAMPLE ---
    if (order.venue === "paper") {
      return {
        ok: true,
        details: {
          mode: "paper",
          order,
          evidence,
          executedAt: new Date().toISOString(),
        },
      };
    }

    // --- REAL VENUE: implement separately (Hyperliquid, etc.) ---
    // Here you MUST inject a real exchange client; do not create it implicitly.
    throw new Error("Real venue execution not configured. Inject exchange client.");
  }
}