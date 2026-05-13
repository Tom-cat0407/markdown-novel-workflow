#!/usr/bin/env python3
"""Export clean submission text from Markdown chapter files."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


def clean_markdown(text: str) -> str:
    lines: list[str] = []
    in_fence = False
    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue

        stripped = line.strip()
        if not stripped:
            continue

        # Convert Markdown headings to plain chapter/title lines.
        stripped = re.sub(r"^#{1,6}\s*", "", stripped)

        # Remove common inline Markdown marks while keeping Chinese punctuation.
        stripped = stripped.replace("**", "").replace("__", "")
        stripped = re.sub(r"`([^`]+)`", r"\1", stripped)
        stripped = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", stripped)

        lines.append(stripped)

    return "\n".join(lines).strip() + "\n"


def export_file(src: Path, dest: Path, force: bool) -> None:
    if not src.exists():
        raise SystemExit(f"Source file not found: {src}")
    if dest.exists() and not force:
        raise SystemExit(f"Refusing to overwrite existing file: {dest}")

    text = src.read_text(encoding="utf-8", errors="replace")
    cleaned = clean_markdown(text)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(cleaned, encoding="utf-8")
    print(f"Exported: {dest}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Export clean txt submission files from Markdown.")
    parser.add_argument("--src", required=True, help="Markdown source file.")
    parser.add_argument("--dest", required=True, help="Output txt file.")
    parser.add_argument("--force", action="store_true", help="Overwrite output file.")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    export_file(Path(args.src).resolve(), Path(args.dest).resolve(), args.force)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
