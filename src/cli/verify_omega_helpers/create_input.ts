// src/cli/verify_omega_helpers/create_input.ts
function seededRandom(seed: number): () => number {
  let x = seed >>> 0;
  return () => {
    x = (Math.imul(x, 1664525) + 1013904223) >>> 0;
    return x / 4294967296;
  };
}

export function createTestInput(opts?: { seed?: number }): RawInput {
  const seed = opts?.seed ?? 42;
  const rnd = seededRandom(seed);
  const timestamp = 1700000000000 + seed;
  const testId = `verification_run_seed_${seed}`;

  return {
    type: 'test_verification',
    timestamp,
    embeddingData: Array.from({ length: 512 }, (_, i) =>
      Math.sin(i * 0.1) * 0.5 + 0.5
    ),
    latentState: {
      energy: Array.from({ length: 6 }, (_, i) => Math.cos(i * 0.2)),
      dynamics: Array.from({ length: 6 }, (_, i) => Math.sin(i * 0.3)),
      structure: Array.from({ length: 6 }, (_, i) => (i % 3) / 3),
      meta: Array.from({ length: 6 }, (_, i) => i / 6),
    },
    theta: Array.from({ length: 1024 }, () => rnd() * 2 - 1),
    metadata: {
      testId,
      seed,
      purpose: 'invariant_verification',
      deterministic: true,
      version: 'Ω-1.0.0'
    },
  };
}

// Define RawInput interface
export interface RawInput {
  type: string;
  timestamp: number;
  embeddingData: number[];
  latentState: {
    energy: number[];
    dynamics: number[];
    structure: number[];
    meta: number[];
  };
  theta: number[];
  metadata: {
    testId: string;
    seed: number;
    purpose: string;
    deterministic: boolean;
    version: string;
  };
}