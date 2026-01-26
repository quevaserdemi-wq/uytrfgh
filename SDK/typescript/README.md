# KBPS TypeScript SDK

Spec-first TypeScript SDK derived from OpenAPI specifications. Generated code
lives under `src/generated/` and should not be edited manually. Hand-written
wrappers in `src/` provide a thin stable interface.

## Generate from spec

Requires Java (OpenAPI Generator CLI) or Docker if you configure the generator
to run in Docker.

```bash
npm run generate
```

## Build

```bash
npm run build
```

## Usage

```ts
import { KBPSClient, canonicalize, validate } from "@kbps/sdk";

const client = new KBPSClient({ baseUrl: "https://kbps.example.com/api/v1" });
const canon = await canonicalize(client, { data: { value: "café" } });
const result = await validate(client, { data: { value: "café" } });
```
