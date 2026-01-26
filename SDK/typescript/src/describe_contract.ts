export function describe_contract(): {
  id: string;
  name: string;
  version: string;
  tools: string[];
} {
  return {
    id: "KBPS_SDK",
    name: "KBPS Spec-First SDK",
    version: "0.1.0",
    tools: ["kbps.canonicalize", "kbps.validate", "kbps.describe_contract"],
  };
}
