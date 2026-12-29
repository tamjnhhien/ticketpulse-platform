from pathlib import Path

import pytest
from validate_evidence import check_file, load_validator, main

FIXTURES = Path(__file__).parent / "fixtures"
VALIDATOR = load_validator()


@pytest.mark.parametrize("path", sorted((FIXTURES / "valid").glob("*.json")), ids=lambda p: p.stem)
def test_accepts_valid_record(path):
    assert check_file(path, VALIDATOR) == []


# Each invalid fixture breaks one rule; the message must name that rule, not an unrelated one.
EXPECTED = {
    "date-without-time": "date-time",
    "documented-with-metrics": "'metrics' is not one of",
    "documented-with-result": "'result' is not one of",
    "documented-without-source-url": "source_url",
    "id-differs-from-file-name": "file name",
    "impossible-date": "date-time",
    "measured-with-empty-metrics": "$.metrics",
    "measured-without-metrics": "'metrics'",
    "measured-without-run-url": "run_url",
    "nan-metric": "NaN",
    "run-url-of-another-repo": "$.run_url",
    "short-commit": "$.commit",
    "unknown-field": "note",
    "unknown-status": "$.status",
    "validated-without-commit": "commit",
}


def test_every_invalid_fixture_is_covered():
    assert {p.stem for p in (FIXTURES / "invalid").glob("*.json")} == set(EXPECTED)


@pytest.mark.parametrize("name", EXPECTED)
def test_rejects_invalid_record(name):
    errors = check_file(FIXTURES / "invalid" / f"{name}.json", VALIDATOR)
    assert any(EXPECTED[name] in error for error in errors), errors


def test_exit_codes(tmp_path, capsys):
    assert main([str(tmp_path)]) == 0
    assert "0 files" in capsys.readouterr().out
    assert main([str(FIXTURES / "valid")]) == 0
    assert main([str(FIXTURES / "invalid")]) == 1
    assert main([str(tmp_path / "missing")]) == 2
