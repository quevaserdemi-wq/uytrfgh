// src/system/intent_pool.ts
// IntentPool: append-only storage for multi-agent intent proposals
import fs from "fs";
import path from "path";
import crypto from "crypto";
import type { AgentIntent, ProposedIntentReceipt } from "./system_root.js";

export class IntentPool {
  private file: string;
  private intents: Map<string, AgentIntent> = new Map();

  constructor(file = "./var/intents.jsonl") {
    this.file = file;
    this.ensureDirectoryExists();
    this.loadExistingIntents();
  }

  private ensureDirectoryExists() {
    const dir = path.dirname(this.file);
    if (!fs.existsSync(dir)) {
      fs.mkdirSync(dir, { recursive: true });
    }
  }

  private loadExistingIntents() {
    if (!fs.existsSync(this.file)) return;

    const lines = fs.readFileSync(this.file, "utf-8").trim().split("\n");
    for (const line of lines) {
      if (!line.trim()) continue;
      try {
        const record: AgentIntent & { intentId: string } = JSON.parse(line);
        this.intents.set(record.intentId, record);
      } catch (error) {
        console.warn("Failed to parse intent record:", error);
      }
    }
  }

  private generateIntentId(): string {
    return crypto.randomUUID();
  }

  private hashIntent(intent: AgentIntent): string {
    const canonical = JSON.stringify({
      agentId: intent.agentId,
      type: intent.type,
      payload: intent.payload,
      metadata: intent.metadata,
      proposedAt: intent.proposedAt
    });
    return crypto.createHash("sha256").update(canonical).digest("hex");
  }

  async propose(intent: Omit<AgentIntent, "proposedAt">): Promise<ProposedIntentReceipt> {
    const proposedAt = new Date().toISOString();
    const fullIntent: AgentIntent = { ...intent, proposedAt };
    const intentId = this.generateIntentId();
    const intentHash = this.hashIntent(fullIntent);

    const record = {
      intentId,
      ...fullIntent
    };

    // Append to file
    fs.appendFileSync(this.file, JSON.stringify(record) + "\n");

    // Store in memory
    this.intents.set(intentId, fullIntent);

    return {
      intentId,
      intentHash,
      agentId: intent.agentId,
      correlationId: intent.metadata?.correlationId
    };
  }

  getIntent(intentId: string): AgentIntent | undefined {
    return this.intents.get(intentId);
  }

  getIntentsByCorrelationId(correlationId: string): AgentIntent[] {
    return Array.from(this.intents.values()).filter(
      intent => intent.metadata?.correlationId === correlationId
    );
  }

  getIntentsByIds(intentIds: string[]): AgentIntent[] {
    return intentIds.map(id => this.intents.get(id)).filter(Boolean) as AgentIntent[];
  }
}