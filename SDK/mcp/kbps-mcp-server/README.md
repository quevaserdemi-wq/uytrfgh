# KBPS MCP Server

This MCP server is subordinated to the KBPS SDK. It exposes tools that call the
SDK only and inherits its limits (base URL, validation, error semantics).

## Policy

- `KBPS_BASE_URL` is mandatory and fixed at startup.
- `KBPS_MAX_PAYLOAD_BYTES` controls input size (default 1MB).

## Tools

- `kbps.canonicalize`
- `kbps.validate`

## Wiring

`createServer()` returns the tool registry. Integrate it with your MCP runtime
of choice (transport not included in this repo).
