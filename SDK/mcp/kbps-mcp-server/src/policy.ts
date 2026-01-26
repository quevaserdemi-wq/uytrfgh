export type KBPSPolicy = {
  baseUrl: string;
  maxPayloadBytes: number;
  allowExperimental?: boolean;
};

export function loadPolicyFromEnv(): KBPSPolicy {
  const baseUrl = process.env.KBPS_BASE_URL;
  if (!baseUrl) {
    throw new Error("KBPS_BASE_URL is required for MCP policy.");
  }
  const maxPayloadBytes = Number.parseInt(
    process.env.KBPS_MAX_PAYLOAD_BYTES ?? "1048576",
    10,
  );
  return {
    baseUrl,
    maxPayloadBytes: Number.isNaN(maxPayloadBytes) ? 1048576 : maxPayloadBytes,
    allowExperimental: process.env.KBPS_ALLOW_EXPERIMENTAL === "true",
  };
}

export function assertPayloadSize(payload: unknown, maxBytes: number): void {
  const json = JSON.stringify(payload);
  const size = Buffer.byteLength(json, "utf8");
  if (size > maxBytes) {
    throw new Error(`Payload exceeds ${maxBytes} bytes.`);
  }
}
