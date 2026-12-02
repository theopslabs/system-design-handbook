#!/usr/bin/env python3
"""Automated quality-gate validator for the System Design Handbook."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Iterable

REQUIRED_MODULE_HEADINGS = [
    "## 1. Overview and Learning Objectives",
    "## 2. Core Concepts and Architecture Explanations",
    "## 3. Mermaid Architecture Diagrams",
    "## 4. Real-World Engineering Scenarios",
    "## 5. Design Decisions and Trade-Offs",
    "## 6. Technology Comparisons",
    "## 7. Best Practices and Anti-Patterns",
    "## 8. Hands-On Examples",
    "## 9. Practical Exercises",
    "## 10. System Design Interview Questions",
    "## 11. Official References and Further Reading",
]

EXPECTED_MODULES = [
    ("00", "00-fundamentals"),
    ("01", "01-requirements"),
    ("02", "02-architecture-patterns"),
    ("03", "03-networking"),
    ("04", "04-databases"),
    ("05", "05-caching"),
    ("06", "06-messaging"),
    ("07", "07-scalability"),
    ("08", "08-reliability"),
    ("09", "09-security"),
    ("10", "10-observability"),
    ("11", "11-real-world-case-studies"),
]

SUPPORTED_MERMAID_PREFIXES = (
    "flowchart",
    "graph",
    "sequenceDiagram",
    "stateDiagram-v2",
    "stateDiagram",
    "classDiagram",
    "erDiagram",
    "xychart-beta",
)

LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
INLINE_CODE_RE = re.compile(r"`+[^`]*`+")
PLACEHOLDER_RE = re.compile(r"\b(?:TODO|TBD)\b", re.IGNORECASE)
PROGRESS_ROW_RE = re.compile(
    r"^\|\s*`(\d{2})`\s*\|[^|]+\|\s*`([^`]+)`\s*\|\s*`([^`]+)`\s*\|"
)


def find_repo_root(start: Path) -> Path:
    """Resolve the handbook repository root from this script's location."""
    return start.resolve().parents[2]


def strip_code_fences(lines: list[str]) -> tuple[list[tuple[int, str]], list[tuple[int, list[str]]], list[str]]:
    """Separate prose lines from fenced code blocks and detect unclosed fences."""
    prose: list[tuple[int, str]] = []
    mermaid_blocks: list[tuple[int, list[str]]] = []
    errors: list[str] = []

    in_fence = False
    fence_lang = ""
    fence_start = 0
    current_block: list[str] = []

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if stripped.startswith("```"):
            if not in_fence:
                in_fence = True
                fence_lang = stripped[3:].strip().lower()
                fence_start = idx
                current_block = []
            else:
                if fence_lang == "mermaid":
                    mermaid_blocks.append((fence_start, current_block))
                in_fence = False
                fence_lang = ""
            continue

        if in_fence:
            current_block.append(line)
        else:
            prose.append((idx, line))

    if in_fence:
        errors.append(f"Unclosed code fence starting at line {fence_start}")

    return prose, mermaid_blocks, errors


def validate_mermaid_block(block_lines: list[str], source_label: str) -> list[str]:
    """Validate that a Mermaid block starts with a supported diagram declaration."""
    for raw in block_lines:
        stripped = raw.strip()
        if not stripped or stripped.startswith("%%"):
            continue
        if any(stripped.startswith(prefix) for prefix in SUPPORTED_MERMAID_PREFIXES):
            return []
        return [
            f"{source_label}: Unsupported or invalid Mermaid header '{stripped}'. "
            f"Expected one of: {', '.join(SUPPORTED_MERMAID_PREFIXES)}"
        ]
    return [f"{source_label}: Empty Mermaid diagram block"]


def validate_markdown_file(path: Path, repo_root: Path) -> list[str]:
    """Validate code fences, Mermaid blocks, and relative links in a Markdown file."""
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()

    prose, mermaid_blocks, fence_errors = strip_code_fences(lines)
    for err in fence_errors:
        errors.append(f"{path.relative_to(repo_root)}: {err}")

    for start_line, block in mermaid_blocks:
        errors.extend(
            validate_mermaid_block(block, f"{path.relative_to(repo_root)}:{start_line}")
        )

    for line_no, line in prose:
        line_without_inline_code = INLINE_CODE_RE.sub("", line)
        for match in LINK_RE.finditer(line_without_inline_code):
            target = match.group(1).strip()
            if (
                not target
                or target.startswith("#")
                or target.startswith("http://")
                or target.startswith("https://")
                or target.startswith("mailto:")
            ):
                continue
            target_path_str = target.split("#", 1)[0]
            if not target_path_str:
                continue
            resolved = (path.parent / target_path_str).resolve()
            if not resolved.exists():
                errors.append(
                    f"{path.relative_to(repo_root)}:{line_no}: Broken relative link '{target}'"
                )

    return errors


def validate_module(path: Path, repo_root: Path) -> list[str]:
    """Validate a module README.md against the 11-section standard and quality gates."""
    if not path.exists():
        return [f"Module file not found: {path}"]

    errors = validate_markdown_file(path, repo_root)
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    prose, mermaid_blocks, _ = strip_code_fences(lines)

    prose_lines_only = [line.strip() for _, line in prose]
    last_pos = -1
    for heading in REQUIRED_MODULE_HEADINGS:
        try:
            pos = prose_lines_only.index(heading)
        except ValueError:
            errors.append(
                f"{path.relative_to(repo_root)}: Missing required heading '{heading}'"
            )
            continue
        if pos < last_pos:
            errors.append(
                f"{path.relative_to(repo_root)}: Heading '{heading}' is out of order"
            )
        last_pos = pos

    if not mermaid_blocks:
        errors.append(
            f"{path.relative_to(repo_root)}: Module must contain at least one Mermaid diagram"
        )

    translation_path = path.parent / "README.my.md"
    if path.name == "README.md" and not translation_path.exists():
        errors.append(
            f"{path.relative_to(repo_root)}: Missing required Burmese translation '{translation_path.relative_to(repo_root)}'"
        )

    for line_no, line in prose:
        if PLACEHOLDER_RE.search(INLINE_CODE_RE.sub("", line)):
            errors.append(
                f"{path.relative_to(repo_root)}:{line_no}: Unresolved placeholder (TODO/TBD) found"
            )

    return errors


def validate_progress_sync(repo_root: Path) -> list[str]:
    """Check that PROGRESS.md accurately tracks all modules and matches files on disk."""
    errors: list[str] = []
    progress_path = repo_root / "PROGRESS.md"
    if not progress_path.exists():
        return ["Missing PROGRESS.md at repository root"]

    found_modules: dict[str, tuple[str, str]] = {}
    for line in progress_path.read_text(encoding="utf-8").splitlines():
        match = PROGRESS_ROW_RE.match(line)
        if match:
            mod_id, rel_path, status = match.groups()
            found_modules[mod_id] = (rel_path, status)

    for mod_id, folder in EXPECTED_MODULES:
        expected_rel = f"docs/{folder}/README.md"
        if mod_id not in found_modules:
            errors.append(f"PROGRESS.md: Missing roadmap entry for module '{mod_id}'")
            continue
        rel_path, status = found_modules[mod_id]
        if rel_path != expected_rel:
            errors.append(
                f"PROGRESS.md: Module '{mod_id}' path '{rel_path}' != expected '{expected_rel}'"
            )
        module_file = repo_root / expected_rel
        if status in {"In Review", "Approved"} and not module_file.exists():
            errors.append(
                f"PROGRESS.md: Module '{mod_id}' marked '{status}' but {expected_rel} does not exist"
            )
        if status == "Planned" and module_file.exists():
            errors.append(
                f"PROGRESS.md: Module '{mod_id}' has {expected_rel} on disk but is still marked 'Planned'"
            )

    return errors


def validate_structure(repo_root: Path) -> list[str]:
    """Verify required root governance files, harness files, and directories exist."""
    errors: list[str] = []
    required_paths = [
        repo_root / "AGENTS.md",
        repo_root / "README.md",
        repo_root / "PROGRESS.md",
        repo_root / "diagrams",
        repo_root / "docs" / "_harness" / "architecture-and-requirements.md",
        repo_root / "docs" / "_harness" / "glossary.md",
        repo_root / "docs" / "_harness" / "module-template.md",
        repo_root / "docs" / "_harness" / "validate_handbook.py",
    ]
    for _, folder in EXPECTED_MODULES:
        required_paths.append(repo_root / "docs" / folder)

    for req in required_paths:
        if not req.exists():
            errors.append(f"Missing required path: {req.relative_to(repo_root)}")

    return errors


def iter_markdown_files(repo_root: Path) -> Iterable[Path]:
    """Yield all repository Markdown files under root and docs/."""
    for root_md in ("AGENTS.md", "README.md", "PROGRESS.md"):
        candidate = repo_root / root_md
        if candidate.exists():
            yield candidate
    docs_dir = repo_root / "docs"
    if docs_dir.exists():
        yield from sorted(docs_dir.rglob("*.md"))


def validate_all(repo_root: Path) -> tuple[list[str], int]:
    """Run full repository validation and return (errors, modules_checked)."""
    errors: list[str] = []
    errors.extend(validate_structure(repo_root))
    errors.extend(validate_progress_sync(repo_root))

    for md_file in iter_markdown_files(repo_root):
        errors.extend(validate_markdown_file(md_file, repo_root))

    diagrams_dir = repo_root / "diagrams"
    if diagrams_dir.exists():
        for mmd_file in sorted(diagrams_dir.rglob("*.mmd")):
            block_lines = mmd_file.read_text(encoding="utf-8").splitlines()
            errors.extend(
                validate_mermaid_block(block_lines, str(mmd_file.relative_to(repo_root)))
            )

    modules_checked = 0
    for _, folder in EXPECTED_MODULES:
        module_readme = repo_root / "docs" / folder / "README.md"
        if module_readme.exists():
            modules_checked += 1
            errors.extend(validate_module(module_readme, repo_root))

    return errors, modules_checked


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate System Design Handbook artifacts.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--all", action="store_true", help="Validate entire repository structure and modules.")
    group.add_argument("--module", type=Path, help="Validate a single module README.md file.")
    args = parser.parse_args()

    repo_root = find_repo_root(Path(__file__))

    if args.all:
        errors, modules_checked = validate_all(repo_root)
        if errors:
            print("VALIDATION FAILED:")
            for err in errors:
                print(f"  - {err}")
            return 1
        print(
            f"VALIDATION PASSED: Repository structure, links, PROGRESS.md sync, "
            f"and {modules_checked} authored module(s) verified."
        )
        return 0

    module_path = args.module if args.module.is_absolute() else (Path.cwd() / args.module).resolve()
    errors = validate_module(module_path, repo_root)
    if errors:
        print("MODULE VALIDATION FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1
    print(f"MODULE VALIDATION PASSED: {module_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
