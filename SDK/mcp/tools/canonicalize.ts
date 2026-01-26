import { KBPSClient, canonicalize } from "@kbps/sdk";

export async function run(args: { input: unknown }) {
  const baseUrl = process.env.KBPS_BASE_URL;
  if (!baseUrl) {
    throw new Error("KBPS_BASE_URL is required.");
  }
  const client = new KBPSClient({
    baseUrl,
    apiKey: process.env.KBPS_API_KEY,
  });
  return canonicalize(client, args.input);
}
