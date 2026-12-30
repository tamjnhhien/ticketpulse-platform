from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
SITE_DIR = REPO_ROOT / "site"


def _build_site(evidence_dir: Path, out_dir: Path) -> subprocess.CompletedProcess[str]:
    env = {
        **os.environ,
        "EVIDENCE_DIR": str(evidence_dir),
    }
    return subprocess.run(
        ["npx", "astro", "build", "--outDir", str(out_dir)],
        cwd=SITE_DIR,
        env=env,
        capture_output=True,
        text=True,
    )


def test_portal_renders_metrics_and_metadata_in_both_languages(tmp_path: Path) -> None:
    ev_dir = tmp_path / "evidence"
    ev_dir.mkdir()
    record = {
        "id": "smoke-e2e-flow",
        "status": "measured",
        "result": "pass",
        "captured_at": "2027-01-01T12:34:56Z",
        "commit": "209cdc6eab99fc23bb7078b901a82fb994a7a80e",
        "run_url": "https://github.com/tamjnhhien/ticketpulse-platform/actions/runs/123456789",
        "environment": "kind, GitHub-hosted runner",
        "metrics": [
            {
                "name": "order_to_pdf_seconds",
                "value": 3.2,
                "unit": "s",
                "threshold": 60,
            },
            {
                "name": "pdf_size_kb",
                "value": 18.5,
                "unit": "KB",
            },
        ],
    }
    (ev_dir / "smoke-e2e-flow.json").write_text(json.dumps(record), encoding="utf-8")

    out_dir = tmp_path / "dist"
    res = _build_site(ev_dir, out_dir)
    assert res.returncode == 0, f"Build failed:\n{res.stderr}\n{res.stdout}"

    pages = [
        out_dir / "index.html",
        out_dir / "en" / "index.html",
        out_dir / "evidence" / "index.html",
        out_dir / "en" / "evidence" / "index.html",
    ]
    for page in pages:
        html = page.read_text(encoding="utf-8")
        for expected in (
            "order_to_pdf_seconds",
            "3.2",
            "60",
            "pdf_size_kb",
            "18.5",
            "KB",
            "2027-01-01T12:34:56Z",
            "kind, GitHub-hosted runner",
            "209cdc6",
        ):
            assert expected in html, f"Expected '{expected}' in {page.relative_to(out_dir)}"
        assert "209cdc6eab99fc23bb7078b901a82fb994a7a80e" not in html, (
            f"Expected only 7-char commit in {page.relative_to(out_dir)}"
        )


def test_portal_build_fails_on_unknown_evidence_id(tmp_path: Path) -> None:
    ev_dir = tmp_path / "evidence"
    ev_dir.mkdir()
    record = {
        "id": "unregistered-check",
        "status": "validated",
        "result": "pass",
        "captured_at": "2027-01-01T00:00:00Z",
        "commit": "209cdc6eab99fc23bb7078b901a82fb994a7a80e",
        "run_url": "https://github.com/tamjnhhien/ticketpulse-platform/actions/runs/123456789",
        "environment": "ci",
    }
    (ev_dir / "unregistered-check.json").write_text(json.dumps(record), encoding="utf-8")

    res = _build_site(ev_dir, tmp_path / "dist")
    assert res.returncode != 0, "Expected Astro build to fail on unknown evidence id"


def test_portal_build_fails_on_duplicate_evidence_id(tmp_path: Path) -> None:
    ev_dir = tmp_path / "evidence"
    (ev_dir / "dup").mkdir(parents=True)
    record = {
        "id": "smoke-e2e-flow",
        "status": "measured",
        "result": "pass",
        "captured_at": "2027-01-01T00:00:00Z",
        "commit": "209cdc6eab99fc23bb7078b901a82fb994a7a80e",
        "run_url": "https://github.com/tamjnhhien/ticketpulse-platform/actions/runs/123456789",
        "environment": "kind",
        "metrics": [{"name": "latency", "value": 10, "unit": "ms"}],
    }
    (ev_dir / "smoke-e2e-flow.json").write_text(json.dumps(record), encoding="utf-8")
    (ev_dir / "dup" / "smoke-e2e-flow.json").write_text(json.dumps(record), encoding="utf-8")

    res = _build_site(ev_dir, tmp_path / "dist")
    assert res.returncode != 0, "Expected Astro build to fail on duplicate evidence id"
