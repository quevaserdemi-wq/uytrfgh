/**
 * Usage:
 *   node ../../tools/extract_openapi_from_spec.ts
 *
 * Extracts OpenAPI specs from the integrated spec into SDK/openapi/.
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const repoRoot = path.resolve(__dirname, "..");
const require = createRequire(import.meta.url);
const yamlModulePath = path.join(repoRoot, "SDK", "typescript", "node_modules", "yaml");
const YAML: typeof import("yaml") = (() => {
  try {
    return require("yaml");
  } catch (error) {
    return require(yamlModulePath);
  }
})();
const specPath = path.join(
  repoRoot,
  "PHASE_5_SPECIFICATION",
  "05_specification_integrated.yaml",
);
const openapiDir = path.join(repoRoot, "SDK", "openapi");

type OpenApiBlock = {
  source: string;
  text: string;
};

function indentLevel(line: string): number {
  return line.length - line.trimStart().length;
}

function extractOpenapiBlocksFromText(text: string, source: string): OpenApiBlock[] {
  const lines = text.split(/\r?\n/);
  const blocks: OpenApiBlock[] = [];
  for (let i = 0; i < lines.length; i += 1) {
    const line = lines[i];
    if (line.trimStart().startsWith("openapi_specification:")) {
      const keyIndent = indentLevel(line);
      const captured: string[] = [];
      i += 1;
      for (; i < lines.length; i += 1) {
        const nextLine = lines[i];
        if (nextLine.trim() && indentLevel(nextLine) <= keyIndent) {
          i -= 1;
          break;
        }
        captured.push(nextLine);
      }
      blocks.push({
        source,
        text: normalizeBlock(captured),
      });
    }
  }

  // Fallback: detect embedded OpenAPI docs by locating "openapi:" lines.
  if (blocks.length === 0) {
    for (let i = 0; i < lines.length; i += 1) {
      if (lines[i].trimStart().startsWith("openapi:")) {
        const keyIndent = indentLevel(lines[i]);
        const captured: string[] = [];
        for (let j = i; j < lines.length; j += 1) {
          const nextLine = lines[j];
          if (j > i && nextLine.trim() && indentLevel(nextLine) <= keyIndent) {
            break;
          }
          captured.push(nextLine);
        }
        blocks.push({
          source,
          text: normalizeBlock(captured),
        });
      }
    }
  }

  return blocks.filter((block) => block.text.trim().length > 0);
}

function normalizeBlock(lines: string[]): string {
  let baseIndent: number | null = null;
  for (const line of lines) {
    if (line.trim()) {
      baseIndent = indentLevel(line);
      break;
    }
  }
  if (baseIndent === null) {
    return "";
  }
  const normalized = lines.map((line) => {
    if (!line.trim()) {
      return "";
    }
    return line.length >= baseIndent ? line.slice(baseIndent) : line.trimStart();
  });
  return `${normalized.join("\n").trim()}\n`;
}

function classifyOpenApi(text: string): "canonicalization" | "validation" | "unknown" {
  const lower = text.toLowerCase();
  if (lower.includes("canonicalize") || lower.includes("/canonical")) {
    return "canonicalization";
  }
  if (lower.includes("validate") || lower.includes("/validate")) {
    return "validation";
  }
  return "unknown";
}

function parseYaml(text: string): Record<string, unknown> {
  const parsed = YAML.parse(text);
  if (!parsed || typeof parsed !== "object" || !("openapi" in parsed)) {
    throw new Error("Parsed OpenAPI does not contain a top-level 'openapi' key.");
  }
  return parsed as Record<string, unknown>;
}

function writeOpenApi(pathname: string, content: string): void {
  fs.writeFileSync(pathname, content, "utf8");
  parseYaml(content);
}

function walkForOpenApiFiles(root: string): string[] {
  const results: string[] = [];
  const ignore = new Set(["node_modules", ".git", "dist", "generated"]);

  const stack = [root];
  while (stack.length) {
    const current = stack.pop();
    if (!current) {
      continue;
    }
    const entries = fs.readdirSync(current, { withFileTypes: true });
    for (const entry of entries) {
      if (entry.isDirectory()) {
        if (!ignore.has(entry.name)) {
          stack.push(path.join(current, entry.name));
        }
        continue;
      }
      if (!entry.isFile()) {
        continue;
      }
      const fullPath = path.join(current, entry.name);
      if (!/\.(ya?ml|json)$/i.test(entry.name)) {
        continue;
      }
      const content = fs.readFileSync(fullPath, "utf8");
      if (content.includes("openapi:")) {
        results.push(fullPath);
      }
    }
  }
  return results;
}

function main(): void {
  if (!fs.existsSync(specPath)) {
    throw new Error(`Spec file not found: ${specPath}`);
  }
  fs.mkdirSync(openapiDir, { recursive: true });

  const specText = fs.readFileSync(specPath, "utf8");
  let blocks = extractOpenapiBlocksFromText(specText, specPath);

  if (blocks.length < 2) {
    const candidates = walkForOpenApiFiles(repoRoot);
    const collected: OpenApiBlock[] = [];
    for (const candidate of candidates) {
      const content = fs.readFileSync(candidate, "utf8");
      if (content.includes("openapi:")) {
        collected.push({ source: candidate, text: content });
      }
    }
    blocks = collected;
  }

  if (blocks.length < 2) {
    throw new Error(`Expected 2 OpenAPI specs, found ${blocks.length}.`);
  }

  const canonicalPath = path.join(openapiDir, "canonicalization.openapi.yaml");
  const validationPath = path.join(openapiDir, "validation.openapi.yaml");

  let canonicalBlock = blocks.find((block) => classifyOpenApi(block.text) === "canonicalization");
  let validationBlock = blocks.find((block) => classifyOpenApi(block.text) === "validation");

  if (!canonicalBlock || !validationBlock) {
    const openapi1 = path.join(openapiDir, "openapi_1.yaml");
    const openapi2 = path.join(openapiDir, "openapi_2.yaml");
    console.warn(
      "Heuristics failed. Writing openapi_1.yaml and openapi_2.yaml instead.",
    );
    writeOpenApi(openapi1, blocks[0].text);
    writeOpenApi(openapi2, blocks[1].text);
    console.log(openapi1);
    console.log(openapi2);
    return;
  }

  writeOpenApi(canonicalPath, canonicalBlock.text);
  writeOpenApi(validationPath, validationBlock.text);
  console.log(canonicalPath);
  console.log(validationPath);
}

main();
