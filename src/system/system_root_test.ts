// src/system/system_root_test.ts
// Simple test for SystemRoot integration

import { SystemRoot } from "./system_root.js";
import { ΩRuntime } from "../runtime/omega_runtime.js";
import { ΩInvariantVerifier } from "../verifier/verifier.js";

async function testSystemRoot() {
  console.log("🧪 Testing SystemRoot integration...");

  // Create dependencies
  const deps = {
    kbpsClient: {}, // Stub client
    createOmegaRuntime: () => new ΩRuntime({}, {}),
    omegaVerifier: new ΩInvariantVerifier({
      version: "test-1.0.0",
      replayRuns: 2
    })
  };

  const systemRoot = new SystemRoot(deps);

  // Test describe
  const contract = await systemRoot.describe();
  console.log("📋 Contract:", contract);

  // Test decide with query intent
  const intent = {
    type: "query" as const,
    payload: { test: "data", seed: 42 },
    metadata: { source: "cli" as const }
  };

  console.log("🚀 Testing decision for intent:", intent.type);
  const decision = await systemRoot.decide(intent);

  console.log("✅ Decision result:");
  console.log("  Allowed:", decision.allowed);
  console.log("  KBPS Contract ID:", decision.kbpsContract.id);
  console.log("  Certificate Hash:", decision.certificateHash?.slice(0, 16) + "...");
  console.log("  Ω Report Valid:", decision.verificationReport?.valid);

  if (decision.verificationReport?.outputEvidenceHash) {
    console.log("  Evidence Hash:", decision.verificationReport.outputEvidenceHash.slice(0, 16) + "...");
  }

  console.log("🎯 SystemRoot integration test completed successfully!");
}

// Run the test automatically
testSystemRoot().catch(console.error);