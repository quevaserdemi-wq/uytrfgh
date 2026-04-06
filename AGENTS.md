# AGENTS.md

## Cursor Cloud specific instructions

### Overview

This is the **Omega System (Ω-System)** — a formally verified, evidence-carrying trading decision system written in TypeScript/Node.js. It has no external service dependencies (no databases, no Docker). All external integrations (KBPS services, exchanges) are stubbed with graceful fallbacks.

### Project structure

- **Root (`/workspace`)**: Core Ω-System — runtime, verifier, CLI tools, SystemRoot, TradeExecutor, DecisionJournal
- **`SDK/typescript`**: KBPS TypeScript SDK (`@kbps/sdk`) — canonicalization/validation client stubs
- **`SDK/mcp`**: MCP server (`@kbps/mcp`) — exposes `cerberus.system.decide` tool via Model Context Protocol

### Build and run

The root project has pre-existing TypeScript errors in `src/system/system_root.ts` (narrow type literals vs `string`). The `dist/` directory ships pre-built and is **not** tracked in git. All npm scripts (verify, tests) run from `dist/` and work correctly despite the `tsc` errors.

Commands (all from `/workspace`):
- `npm run build` — compiles TypeScript (will report 2 pre-existing errors but is non-blocking since dist is pre-built)
- `npm run verify` — runs Ω-Core formal verification with deterministic seed (default: 42)
- `npm run test:system-root` — integration test for SystemRoot (KBPS + Ω pipeline)
- `npm run test:trade-executor` — integration test for paper trade execution
- `npm run verify:full` — runs verification across multiple seeds

### Lint

ESLint and `@typescript-eslint` are installed as devDependencies but **no ESLint config file** (`.eslintrc.*` or `eslint.config.*`) exists in the repository. Running `npx eslint src/` will fail with "couldn't find a configuration file."

### SDK sub-packages

To install and build sub-packages:
```
cd SDK/typescript && npm install && npm run build
cd SDK/mcp && npm install  # build has same pre-existing TS errors as root; dist is pre-built
```

### Key caveats

- The system uses ES modules (`"type": "module"` in package.json) with `NodeNext` module resolution.
- No test framework (jest/vitest/mocha) is used; tests are standalone `.ts` files compiled to `.js` and run directly with `node`.
- Verification reports are written to `./verification_reports/` (gitignored).
- The DecisionJournal writes append-only JSONL files to the working directory.
