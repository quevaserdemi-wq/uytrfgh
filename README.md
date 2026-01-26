# Ω-System con Verificación Formal y Evidence Hash

Sistema Ω-Core con verificación automática de invariantes algebraicos y evidence hash canónico.

## 🚀 Características

- **Ω-Core puro**: Función matemática sin efectos secundarios
- **Verificación en tiempo real**: 4 invariantes verificados
- **Evidence hash canónico**: Hash determinista del output normalizado
- **Determinismo garantizado**: Mismo seed → mismo evidence hash
- **Certificado de integridad**: Hash del reporte completo
- **Tracing no intrusivo**: Instrumentación completa

## 🧾 Evidence Hash (tamper-evident)

El verificador calcula un **hash canónico del output** (normalizado) para cada run:
- `outputEvidenceHash`: hash principal del output (run 0)
- `replayEvidence[]`: hashes por run para detectar drift/no-determinismo
- `certificateHash`: hash del reporte completo para integridad

**Campos ignorados en normalización:**
- `executionId`
- `processingTime`, `processingTimeMs`
- `timestamp` runtime

## 📋 Invariantes Verificados

1. **Pureza**: No escrituras externas en Ω-core
2. **Inmutabilidad de θ**: Hash completo de bytes del snapshot
3. **Consistencia de cache**: Protocolo estructural HIT/MISS
4. **Determinismo**: Output idéntico en ejecuciones repetidas

## 🛠️ Uso

### Verificación Básica
```bash
npm run verify
```

### Verificación con Seed Específico
```bash
OMEGA_VERIFY_SEED=12345 npm run verify
```

### Verificación en CI/CD
```bash
CI=true npm run verify
```

### Suite Completa de Seeds
```bash
npm run verify:full
```

### Test de Determinismo Extremo
```bash
npm run test:determinism
```

## 📊 Output de Ejemplo

```
🔍 Ω-Verifier v1.0.0 FINAL (Evidence Hash)
==================================================
✅ Seed determinista: 42
📊 Modo: local

📥 Input generado:
   ID: verification_run_seed_42
   Seed: 42
   Timestamp: 1700000000042

🚀 Ejecutando verificación...

📊 RESULTADOS DE VERIFICACIÓN:
==================================================
Estado: ✅ APROBADO
Tiempo: 356ms
Seed: 42
Trace ID: trace_7f8e9a1b2c3d
Eventos registrados: 168

🔐 Evidence hash (output):
   3f8d4e7a9b2c6f5e1a8d9c7b2e4f6a5c8d3e7f9a1b2c4d6e8f0a2b4c6d8e0f

🔁 EVIDENCE POR REPLAY RUN:
  run 0: 3f8d4e7a9b2c6f5e1a8d9c7b2e4f6a5c8d3e7f9a1b2c4d6e8f0a2b4c6d8e0f ✅
  run 1: 3f8d4e7a9b2c6f5e1a8d9c7b2e4f6a5c8d3e7f9a1b2c4d6e8f0a2b4c6d8e0f ✅
  run 2: 3f8d4e7a9b2c6f5e1a8d9c7b2e4f6a5c8d3e7f9a1b2c4d6e8f0a2b4c6d8e0f ✅
  Determinismo: ✅ PERFECTO

📜 Certificado de integridad:
   8e9f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b1c2d3e4f5a6b7c8d9e0f

🔍 DETALLE DE INVARIANTES:
✅ no-external-writes: CUMPLE
✅ theta-snapshot-immutability: CUMPLE
✅ cache-conservative: CUMPLE
✅ determinism-replay: CUMPLE

🔐 Hash θ snapshot: 1a2b3c4d5e6f7a8b...
🔐 Hash θ usado:    1a2b3c4d5e6f7a8b...
✅ Hash θ matches: true

✅ TODOS LOS INVARIANTES VERIFICADOS CORRECTAMENTE
Ω-System está operando dentro de las especificaciones formales.

📄 Reporte completo guardado en: ./verification_reports/verification_42_1700000000456.json

🔄 Para reproducir exactamente:
   OMEGA_VERIFY_SEED=42 npm run verify
```

## 🔧 Integración con CI/CD

```yaml
# .github/workflows/verify.yml
name: Ω Verification
on: [push, pull_request]

jobs:
  verify:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
        with:
          node-version: '20'

      - run: npm ci
      - run: npm run build

      - name: Run Ω Verification
        run: |
          CI=true npm run verify

      - name: Save Verification Report
        if: always()
        uses: actions/upload-artifact@v3
        with:
          name: omega-verification-report
          path: verification_reports/

      - name: Check Evidence Hash
        run: |
          # Extraer evidence hash para comparaciones futuras
          echo "EVIDENCE_HASH=$(node -e \"const report=require('./verification_reports/*.json'); console.log(report.outputEvidenceHash)\")" >> $GITHUB_ENV
```

## 🧪 API Programática

```typescript
import { ΩInvariantVerifier } from './verifier/verifier';
import { ΩRuntime } from './runtime/omega_runtime';
import { InMemoryTrace } from './verifier/trace';
import { certificateHashFromReport } from './system/certification';

async function verifySystem() {
  const trace = new InMemoryTrace();
  const runtime = new ΩRuntime(config, { tracer: trace });
  const verifier = new ΩInvariantVerifier(config);

  const report = await verifier.verify(runtime, trace, {
    input: customInput,
    replayRuns: 3
  });

  // Obtener evidence hash
  console.log('Evidence hash:', report.outputEvidenceHash);

  // Verificar determinismo
  const isDeterministic = report.replayEvidence?.every(
    r => r.outputEvidenceHash === report.outputEvidenceHash
  );

  // Generar certificado
  const certHash = certificateHashFromReport(report);

  return {
    valid: report.valid,
    deterministic: isDeterministic,
    evidenceHash: report.outputEvidenceHash,
    certificateHash: certHash,
    report
  };
}
```

## 🎯 Propiedades Garantizadas

1. **Determinismo**: `evidenceHash(Ω(X, θ, seed))` es constante
2. **Integridad**: `certificateHash(report)` detecta modificaciones
3. **Pureza**: Ω-core es función matemática pura
4. **Composicionalidad**: Ω = Γ ∘ Π ∘ Φ algebraicamente
5. **Serializabilidad**: Todo estado es serializable JSON

## 🔍 Debugging

Para debugging detallado:

```bash
# Modo verbose
DEBUG=omega:* npm run verify

# Seed específico con debug
OMEGA_VERIFY_SEED=42 DEBUG=omega:trace npm run verify

# Comparar evidence hashes
node -e "
  const report1 = require('./report1.json');
  const report2 = require('./report2.json');
  console.log('Evidence match:', report1.outputEvidenceHash === report2.outputEvidenceHash);
  console.log('Certificate match:', certificateHashFromReport(report1) === certificateHashFromReport(report2));
"
```

## 🏛️ System Root (Single Sovereign Decision Boundary)

The `SystemRoot` is the authoritative decision-making component that integrates KBPS validation with Ω-System verification:

```typescript
import { SystemRoot } from './src/system/system_root.js';

const systemRoot = new SystemRoot({
  kbpsClient: {}, // KBPS SDK client
  createOmegaRuntime: () => new ΩRuntime(config),
  omegaVerifier: new ΩInvariantVerifier(config)
});

// Make decisions with full evidence chain
const decision = await systemRoot.decide({
  kind: "TRADE_DECIDE",
  market: { venue: "hyperliquid", symbol: "BTC-USD" },
  features: { /* market data */ }
});

if (decision.allowed) {
  // Execute trade with cryptographic evidence
  console.log("Evidence Hash:", decision.verificationReport.outputEvidenceHash);
  console.log("Certificate:", decision.certificateHash);
}
```

### Decision Flow
1. **KBPS Canonicalization**: Deterministic input transformation
2. **KBPS Validation**: Contract compliance checking
3. **Ω Verification**: Invariant verification with evidence hashing
4. **Certificate Generation**: Tamper-evident report signing

### Evidence Chain
Every decision produces:
- **KBPS Evidence**: Canonical intent + validation result
- **Ω Evidence**: Invariant verification report with evidence hash
- **Certificate Hash**: SHA256 of complete decision record

## TradeExecutor

The `TradeExecutor` component handles the execution of trading decisions with evidence preservation.

### Usage
```typescript
import { TradeExecutor } from "./execution/trade_executor.js";

const executor = new TradeExecutor();
const result = await executor.execute(systemDecision, orderRequest);
```

### Order Types
```typescript
type OrderRequest = {
  venue: string;      // "paper", "hyperliquid", etc.
  symbol: string;     // Trading pair symbol
  side: "buy" | "sell";
  qty: number;        // Quantity to trade
  price?: number;     // Optional limit price
  type: "market" | "limit";
};
```

### Execution Results
- **Allowed Decisions**: Execute trades with evidence preservation
- **Denied Decisions**: Return denial reason with full decision context
- **Evidence Preservation**: All executions carry certificate hash and verification details

### Paper Trading
Currently supports paper trading venue for testing:
```typescript
const order = {
  venue: "paper",
  symbol: "BTC",
  side: "buy",
  qty: 1,
  type: "market"
};
```

### Real Venue Integration
Real exchange integration requires:
1. Exchange client injection (not implicit creation)
2. Venue-specific order formatting
3. Error handling and retry logic
4. Evidence preservation across API calls

### Testing
```bash
npm run test:trade-executor
```

## DecisionJournal

The `DecisionJournal` maintains an append-only log of all system decisions in JSONL format for auditability and debugging.

### Features
- **Append-Only**: Immutable decision log that cannot be modified
- **JSONL Format**: One JSON record per line for easy parsing
- **Complete Records**: Full decision context including evidence and timestamps
- **Audit Trail**: Tamper-evident record of all system decisions

### Usage
```typescript
import { DecisionJournal } from "./system/decision_journal.js";

const journal = new DecisionJournal("./decision_journal.jsonl");
journal.append(systemDecision);
```

### Log Format
Each log entry contains:
- Complete `SystemDecision` record
- `journaledAt` timestamp when logged
- All evidence chains and certificate hashes
- KBPS validation results and Ω verification reports

### Integration
The `TradeExecutor` automatically logs all decisions:
```typescript
// Decisions are automatically journaled during execution
const result = await executor.execute(decision, order);
```

## MCP Server

The system exposes sovereign decision-making capabilities through an MCP (Model Context Protocol) server.

### Available Tools

#### `cerberus.system.decide`
Requests a sovereign system decision with formal verification and evidence.

**Input Schema:**
```json
{
  "intent": {
    "type": "trade" | "risk_check" | "query",
    "payload": { /* intent-specific data */ },
    "metadata": {
      "source": "copilot" | "cli" | "api",
      "correlationId": "optional-string"
    }
  }
}
```

**Output Schema:**
```json
{
  "decision": {
    "allowed": boolean,
    "reason": "string",
    "certificateHash": "string",
    "evidenceHash": "string",
    "invariantResults": [
      { "name": "string", "holds": boolean }
    ],
    "timestamp": "ISO-8601-string"
  }
}
```

**Example Usage:**
```typescript
// Request a trade decision
const result = await mcp.call("cerberus.system.decide", {
  intent: {
    type: "trade",
    payload: {
      symbol: "BTC-PERP",
      side: "long", 
      size: 0.5
    },
    metadata: {
      source: "copilot",
      correlationId: "chat-8743"
    }
  }
});
```

### Starting the MCP Server
```bash
cd SDK/mcp
npm run build
npm start
```

### Sovereignty Principle
**Copilot does not decide. Copilot requests.** The MCP tool provides evidence-based reasoning without granting execution capabilities. All decisions maintain Ω-system verification and DecisionJournal audit trails.