// src/execution/trade_executor_test.ts
import { TradeExecutor, type OrderRequest } from "./trade_executor.js";
import { SystemRoot } from "../system/system_root.js";
import { ΩRuntime } from "../runtime/omega_runtime.js";
import { ΩInvariantVerifier } from "../verifier/verifier.js";
import { DecisionJournal } from "../system/decision_journal.js";

async function testTradeExecutor() {
  console.log("🧪 Testing TradeExecutor integration...");

  // Create SystemRoot instance
  const systemRoot = new SystemRoot({
    kbpsClient: {
      canonicalize: async (input: any) => ({ canonical: input, evidence: "stub" }),
      validate: async (canonical: any) => ({ valid: true, evidence: "stub" }),
      describe_contract: async () => ({
        id: "KBPS_SDK_STUB",
        name: "KBPS Spec-First SDK (Development)",
        version: "0.1.0-dev",
        tools: ["kbps.canonicalize", "kbps.validate", "kbps.describe_contract"]
      })
    },
    createOmegaRuntime: () => new ΩRuntime({}, {}),
    omegaVerifier: new ΩInvariantVerifier({ version: "1.0.0" })
  });

  // Test allowed decision
  const intent = { type: "trade" as const, payload: { venue: "paper", symbol: "BTC", side: "buy", qty: 1 }, metadata: { source: "cli" as const } };
  const decision = await systemRoot.decide(intent);

  console.log("📋 Decision:", {
    allowed: decision.allowed,
    certificateHash: decision.certificateHash?.slice(0, 16) + "...",
    evidenceHash: decision.verificationReport?.outputEvidenceHash?.slice(0, 16) + "..."
  });

  // Test TradeExecutor with paper trading
  const journal = new DecisionJournal("./test_decision_journal.jsonl");
  const executor = new TradeExecutor(journal);
  const order: OrderRequest = {
    venue: "paper",
    symbol: "BTC",
    side: "buy",
    qty: 1,
    type: "market"
  };

  const result = await executor.execute(decision, order);
  console.log("📈 Paper trade execution result:", result);

  // Test denied decision (manually create a denied decision)
  const deniedDecision = {
    ...decision,
    allowed: false,
    reason: "Test denial"
  };

  const badResult = await executor.execute(deniedDecision, order);
  console.log("❌ Denied execution result:", badResult);

  console.log("🎯 TradeExecutor integration test completed successfully!");
}

// Run test
testTradeExecutor().catch(console.error);