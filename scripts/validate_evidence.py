#!/usr/bin/env python3
"""Validate TicketPulse Platform evidence JSON files against evidence/schema.json.

Uses jsonschema Draft202012Validator with FormatChecker enabled so RFC 3339
`captured_at` timestamps and URIs are strictly enforced.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Iterable

from jsonschema import Draft202012Validator, FormatChecker

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SCHEMA_PATH = REPO_ROOT / "evidence" / "schema.json"


def build_validator(schema_path: Path = DEFAULT_SCHEMA_PATH) -> Draft202012Validator:
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    format_checker = FormatChecker()
    for required_fmt in ("date-time", "uri"):
        if required_fmt not in format_checker.checkers:
            raise RuntimeError(
                f"jsonschema FormatChecker is missing '{required_fmt}' support. "
                "Install jsonschema[format-nongpl]."
            )
    return Draft202012Validator(schema, format_checker=format_checker)


def discover_evidence_files(target: Path, schema_path: Path) -> list[Path]:
    resolved_schema = schema_path.resolve()
    if target.is_file():
        return [target]
    if not target.exists():
        raise FileNotFoundError(f"Evidence path does not exist: {target}")
    files: list[Path] = []
    for path in sorted(target.rglob("*.json")):
        if path.resolve() == resolved_schema:
            continue
        files.append(path)
    return files


def _reject_constant(value: str) -> None:
    raise ValueError(f"{value} is not valid JSON")


def validate_file(path: Path, validator: Draft202012Validator) -> list[str]:
    try:
        payload = json.loads(
            path.read_text(encoding="utf-8"),
            parse_constant=_reject_constant,
        )
    except ValueError as exc:
        return [f"{path}: invalid JSON ({exc})"]

    errors = sorted(validator.iter_errors(payload), key=lambda err: list(err.path))
    formatted: list[str] = []
    for err in errors:
        location = ".".join(str(p) for p in err.path) or "<root>"
        formatted.append(f"{path}: [{location}] {err.message}")

    if isinstance(payload, dict) and payload.get("id") != path.stem:
        formatted.append(
            f"{path}: [id] '{payload.get('id')}' must match file name '{path.stem}'"
        )
    return formatted


def validate_paths(
    targets: Iterable[Path], schema_path: Path = DEFAULT_SCHEMA_PATH
) -> tuple[int, list[str]]:
    validator = build_validator(schema_path)
    all_files: list[Path] = []
    for target in targets:
        all_files.extend(discover_evidence_files(target, schema_path))

    all_errors: list[str] = []
    for file_path in all_files:
        all_errors.extend(validate_file(file_path, validator))
    return len(all_files), all_errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate TicketPulse Platform evidence JSON files."
    )
    parser.add_argument(
        "paths",
        nargs="*",
        default=[str(REPO_ROOT / "evidence")],
        help="Evidence directories or JSON files to validate (default: evidence/).",
    )
    parser.add_argument(
        "--schema",
        type=Path,
        default=DEFAULT_SCHEMA_PATH,
        help="Path to evidence JSON Schema (default: evidence/schema.json).",
    )
    args = parser.parse_args(argv)

    try:
        count, errors = validate_paths([Path(p) for p in args.paths], args.schema)
    except (FileNotFoundError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    if errors:
        for line in errors:
            print(f"FAIL: {line}", file=sys.stderr)
        print(
            f"Evidence validation failed: {len(errors)} error(s) across {count} file(s).",
            file=sys.stderr,
        )
        return 1

    label = "0 files" if count == 0 else f"{count} file(s)"
    print(f"Evidence validation passed: {label} checked.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
