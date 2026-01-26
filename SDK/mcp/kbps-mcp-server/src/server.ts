import { loadPolicyFromEnv } from "./policy";
import { buildTools, ToolRegistry } from "./tools";

export type MCPServer = {
  tools: ToolRegistry;
};

export function createServer(): MCPServer {
  const policy = loadPolicyFromEnv();
  const tools = buildTools(policy);
  return { tools };
}

export async function startServer(): Promise<void> {
  void createServer();
  throw new Error(
    "MCP transport not configured. Integrate with an MCP runtime to serve tools.",
  );
}
