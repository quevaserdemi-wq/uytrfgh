// src/system/decision_journal.ts
// Append-only decision log (JSONL)
import fs from "fs";
import path from "path";
import type { SystemDecision } from "./system_root.js";

export class DecisionJournal {
  private file: string;

  constructor(file = "./decision_journal.jsonl") {
    this.file = file;
  }

  append(decision: SystemDecision, metadata?: {
    agentId?: string;
    correlationId?: string;
    intentId?: string;
    intentHash?: string;
    decisionId?: string;
    batchId?: string;
  }) {
    const record = {
      ...decision,
      journaledAt: new Date().toISOString(),
      ...(metadata && { metadata })
    };
    fs.appendFileSync(this.file, JSON.stringify(record) + "\n");
  }
}