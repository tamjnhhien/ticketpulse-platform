from __future__ import annotations

import sys
from pathlib import Path

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parent.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import validate_evidence  # noqa: E402

FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"
VALID_DIR = FIXTURES_DIR / "valid"
INVALID_DIR = FIXTURES_DIR / "invalid"
REPO_ROOT = SCRIPTS_DIR.parent


@pytest.mark.parametrize(
    "fixture_name",
    [
        "smoke-e2e-flow.json",
        "chaos-c2-rabbitmq-down.json",
        "aws-terraform-mock-test.json",
        "adr-001-versions.json",
    ],
)
def test_valid_fixtures_pass(fixture_name: str) -> None:
    count, errors = validate_evidence.validate_paths([VALID_DIR / fixture_name])
    assert count == 1
    assert errors == [], f"Unexpected errors for {fixture_name}: {errors}"


@pytest.mark.parametrize(
    ("fixture_name", "expected_snippet"),
    [
        ("bad-measured-empty-metrics.json", "should be non-empty"),
        ("bad-measured-no-run-url.json", "'run_url' is a required property"),
        ("bad-foreign-run-url.json", "does not match"),
        ("bad-captured-at-date.json", "is not a 'date-time'"),
        ("bad-documented-result.json", "should not be valid"),
        ("bad-documented-metrics.json", "should not be valid"),
        ("bad-documented-run-url.json", "should not be valid"),
        ("bad-status-unmeasured.json", "is not one of"),
        ("bad-short-commit.json", "does not match"),
        ("bad-nan-metric.json", "NaN"),
        ("bad-infinity-metric.json", "Infinity"),
        ("filename-mismatch.json", "must match file name"),
    ],
)
def test_invalid_fixtures_fail(fixture_name: str, expected_snippet: str) -> None:
    count, errors = validate_evidence.validate_paths([INVALID_DIR / fixture_name])
    assert count == 1
    assert errors, f"Expected validation error for {fixture_name}, got none"
    joined = "\n".join(errors)
    assert expected_snippet in joined, f"Expected '{expected_snippet}' in:\n{joined}"


def test_empty_evidence_dir_passes_and_prints_zero_files(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    exit_code = validate_evidence.main([str(tmp_path)])
    captured = capsys.readouterr()
    assert exit_code == 0
    assert "0 files" in captured.out


def test_repo_evidence_dir_has_only_schema_in_phase_0(
    capsys: pytest.CaptureFixture[str],
) -> None:
    exit_code = validate_evidence.main([str(REPO_ROOT / "evidence")])
    captured = capsys.readouterr()
    assert exit_code == 0
    assert "0 files" in captured.out


def test_cli_returns_nonzero_on_invalid_fixture(
    capsys: pytest.CaptureFixture[str],
) -> None:
    exit_code = validate_evidence.main([str(INVALID_DIR / "bad-captured-at-date.json")])
    captured = capsys.readouterr()
    assert exit_code == 1
    assert "date-time" in captured.err
