import argparse
from pathlib import Path
from typing import List, Tuple


def _indent_level(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def _extract_openapi_blocks(lines: List[str]) -> List[List[str]]:
    blocks: List[List[str]] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.lstrip().startswith("openapi_specification:"):
            key_indent = _indent_level(line)
            captured: List[str] = []
            i += 1
            while i < len(lines):
                next_line = lines[i]
                if next_line.strip() and _indent_level(next_line) <= key_indent:
                    break
                captured.append(next_line)
                i += 1
            blocks.append(captured)
            continue
        i += 1
    return blocks


def _normalize_block(block: List[str]) -> str:
    base_indent = None
    for line in block:
        if line.strip():
            base_indent = _indent_level(line)
            break
    if base_indent is None:
        return ""

    normalized: List[str] = []
    for line in block:
        if not line.strip():
            normalized.append("")
            continue
        if len(line) >= base_indent:
            normalized.append(line[base_indent:])
        else:
            normalized.append(line.lstrip(" "))
    return "\n".join(normalized).rstrip() + "\n"


def _resolve_output_paths(output_dir: Path) -> Tuple[Path, Path]:
    canonical_path = output_dir / "canonicalization.openapi.yaml"
    validation_path = output_dir / "validation.openapi.yaml"
    return canonical_path, validation_path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Extract OpenAPI specs from KBPS source files."
    )
    parser.add_argument("input", help="Path to source spec file")
    parser.add_argument("output_dir", help="Directory to write OpenAPI files")
    args = parser.parse_args()

    input_path = Path(args.input)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    if not input_path.exists():
        raise FileNotFoundError(f"Input spec not found: {input_path}")

    text = input_path.read_text(encoding="utf-8")
    blocks = _extract_openapi_blocks(text.splitlines())

    if len(blocks) < 2:
        raise ValueError(
            f"Expected at least 2 openapi_specification blocks, found {len(blocks)}."
        )

    canonical_yaml = _normalize_block(blocks[0])
    validation_yaml = _normalize_block(blocks[1])

    canonical_path, validation_path = _resolve_output_paths(output_dir)
    canonical_path.write_text(canonical_yaml, encoding="utf-8")
    validation_path.write_text(validation_yaml, encoding="utf-8")


if __name__ == "__main__":
    main()
