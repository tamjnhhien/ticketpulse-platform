"""Validate evidence records against evidence/schema.json.

Usage: uv run --locked python scripts/validate_evidence.py [DIR]
No records is valid: the portal then shows every check as not measured.
"""

import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = ROOT / "evidence" / "schema.json"
DEFAULT_DIR = ROOT / "evidence" / "results"

# jsonschema silently skips "date-time" when rfc3339-validator is missing.
FORMATS = FormatChecker()
if "date-time" not in FORMATS.checkers:
    raise RuntimeError("date-time format checker is unavailable; install rfc3339-validator")


def _reject_constant(value: str) -> None:
    raise ValueError(f"{value} is not valid JSON")


def load_validator() -> Draft202012Validator:
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FORMATS)


def check_file(path: Path, validator: Draft202012Validator) -> list[str]:
    try:
        record = json.loads(path.read_text(encoding="utf-8"), parse_constant=_reject_constant)
    except ValueError as error:
        return [f"invalid JSON: {error}"]

    errors = []
    for error in validator.iter_errors(record):
        # A failed oneOf says little by itself; report the branch for the declared status.
        details = [e for e in error.context or [] if e.validator != "const"]
        wrong = {e.schema_path[0] for e in error.context or [] if e.validator == "const"}
        relevant = [e for e in details if e.schema_path[0] not in wrong] or [error]
        errors += [f"{e.json_path}: {e.message}" for e in relevant]
    if isinstance(record, dict) and record.get("id") != path.stem:
        errors.append(f"$.id: must match the file name '{path.stem}'")
    return errors


def main(argv: list[str]) -> int:
    directory = Path(argv[0]) if argv else DEFAULT_DIR
    if argv and not directory.is_dir():
        print(f"error: {directory} is not a directory", file=sys.stderr)
        return 2

    validator = load_validator()
    files = sorted(directory.rglob("*.json"))
    failed = 0
    for path in files:
        errors = check_file(path, validator)
        failed += bool(errors)
        for message in errors:
            print(f"{path}: {message}", file=sys.stderr)
    print(f"evidence: {len(files)} files, {failed} invalid")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
