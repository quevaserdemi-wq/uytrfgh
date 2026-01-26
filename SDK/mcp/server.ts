import { Server } from "@modelcontextprotocol/sdk/server";
import { z } from "zod";
import { canonicalize, validate, describe_contract } from "@kbps/sdk";
import { SystemRoot } from "../../src/system/system_root.js";
import { ΩRuntime } from "../../src/runtime/omega_runtime.js";
import { ΩInvariantVerifier } from "../../src/verifier/verifier.js";
import { IntentPool } from "../../src/system/intent_pool.js";
import { DecisionJournal } from "../../src/system/decision_journal.js";

const RequestSchema = z.object({
  method: z.string(),
  params: z.any().optional(),
});

const server = new Server(
  {
    name: "kbps",
    version: "0.1.0",
  },
  {
    capabilities: {
      tools: {},
    },
  }
);

// Initialize SystemRoot for sovereign decisions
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

// Initialize IntentPool and DecisionJournal for multi-agent support
const intentPool = new IntentPool();
const decisionJournal = new DecisionJournal();
// Handler tools/list (MCP spec):
const ListToolsRequestSchema = z.object({ method: z.literal("tools/list") });
server.setRequestHandler(ListToolsRequestSchema, async () => ({
  tools: [
    {
      name: "kbps.canonicalize",
      description: "Canonicalize a payload according to KBPS rules",
      inputSchema: { type: "object", properties: {} },
    },
    {
      name: "kbps.validate",
      description: "Validate a payload against KBPS invariants",
      inputSchema: { type: "object", properties: {} },
    },
    {
      name: "kbps.describe_contract",
      description: "Describe the public KBPS SDK contract",
      inputSchema: { type: "object", properties: {} },
    },
    {
      name: "cerberus.system.decide",
      description: "Request a sovereign system decision with formal verification and evidence",
      inputSchema: {
        type: "object",
        properties: {
          intent: {
            type: "object",
            properties: {
              type: { type: "string", enum: ["trade", "risk_check", "query"] },
              payload: { type: "object" },
              metadata: {
                type: "object",
                properties: {
                  source: { type: "string", enum: ["copilot", "cli", "api"] },
                  correlationId: { type: "string" }
                }
              }
            },
            required: ["type", "payload"]
          }
        },
        required: ["intent"]
      }
    },
    {
      name: "cerberus.intent.propose",
      description: "Propose an intent for later batch decision making",
      inputSchema: {
        type: "object",
        properties: {
          intent: {
            type: "object",
            properties: {
              type: { type: "string", enum: ["trade", "risk_check", "query"] },
              payload: { type: "object" },
              agentId: { type: "string" },
              metadata: {
                type: "object",
                properties: {
                  source: { type: "string", enum: ["copilot", "cli", "api"] },
                  correlationId: { type: "string" }
                }
              }
            },
            required: ["type", "payload", "agentId"]
          }
        },
        required: ["intent"]
      }
    },
    {
      name: "cerberus.system.decide_batch",
      description: "Request batch decisions for multiple proposed intents",
      inputSchema: {
        type: "object",
        properties: {
          correlationId: { type: "string" },
          intentIds: {
            type: "array",
            items: { type: "string" }
          }
        }
      }
    },
  ],
}));

// Handler tools/call (delegación directa, sin lógica):
const ToolsCallRequestSchema = z.object({
  method: z.literal("tools/call"),
  params: z.object({
    name: z.string(),
    arguments: z.record(z.unknown()).optional(),
    client: z.unknown().optional(), // El SDK debe pasar el client aquí
  }),
});
server.setRequestHandler(ToolsCallRequestSchema, async (request, _extra) => {
  const { name, arguments: args, client } = request.params;
  let result;
  switch (name) {
    case "kbps.canonicalize":
      result = await canonicalize(client, args);
      break;
    case "kbps.validate":
      result = await validate(client, args);
      break;
    case "kbps.describe_contract":
      result = describe_contract();
      break;
    case "cerberus.system.decide": {
      const { intent } = args as { intent: any };
      const decision = await systemRoot.decide(intent);
      result = {
        decision: {
          allowed: decision.allowed,
          reason: decision.reason,
          certificateHash: decision.certificateHash,
          evidenceHash: decision.verificationReport?.outputEvidenceHash,
          invariantResults: decision.verificationReport?.results.map((r: any) => ({
            name: r.name,
            holds: r.holds
          })) || [],
          timestamp: decision.verificationReport?.timestamp || new Date().toISOString()
        }
      };
      break;
    }
    default:
      throw new Error(`Unknown tool: ${name}`);
  }
  // MCP espera un objeto con la propiedad 'result' o similar
  return { result };
});
