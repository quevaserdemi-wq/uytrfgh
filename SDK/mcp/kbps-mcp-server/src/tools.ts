import { KBPSClient } from "../../../typescript/src";
import type {
  CanonicalizeRequest,
  CanonicalizeResponse,
  ValidationRequest,
  ValidationResult,
} from "../../../typescript/src";
import { assertPayloadSize, KBPSPolicy } from "./policy";

export type ToolDefinition<Input, Output> = {
  name: string;
  description: string;
  inputSchema: Record<string, unknown>;
  handler: (input: Input) => Promise<Output>;
};

export type ToolRegistry = Record<string, ToolDefinition<unknown, unknown>>;

function ensureObject(input: unknown): Record<string, unknown> {
  if (typeof input !== "object" || input === null) {
    throw new Error("Tool input must be a JSON object.");
  }
  return input as Record<string, unknown>;
}

export function buildTools(policy: KBPSPolicy): ToolRegistry {
  const client = new KBPSClient({ baseUrl: policy.baseUrl });

  const canonicalize: ToolDefinition<CanonicalizeRequest, CanonicalizeResponse> = {
    name: "kbps.canonicalize",
    description: "Canonicalize data with KBPS invariants and evidence.",
    inputSchema: {
      type: "object",
      properties: {
        data: {},
        options: { type: "object" },
        context: { type: "object" },
      },
      required: ["data"],
    },
    handler: async (input) => {
      const payload = ensureObject(input) as CanonicalizeRequest;
      assertPayloadSize(payload, policy.maxPayloadBytes);
      return client.canonicalize(payload);
    },
  };

  const validate: ToolDefinition<ValidationRequest, ValidationResult> = {
    name: "kbps.validate",
    description: "Validate data against KBPS invariants with evidence.",
    inputSchema: {
      type: "object",
      properties: {
        data: {},
        validation_level: { type: "string", enum: ["full"] },
        generate_evidence: { type: "boolean" },
        validation_context: { type: "object" },
      },
      required: ["data"],
    },
    handler: async (input) => {
      const payload = ensureObject(input) as ValidationRequest;
      assertPayloadSize(payload, policy.maxPayloadBytes);
      return client.validate(payload);
    },
  };

  return {
    [canonicalize.name]: canonicalize,
    [validate.name]: validate,
  };
}
