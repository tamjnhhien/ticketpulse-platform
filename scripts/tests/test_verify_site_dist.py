from __future__ import annotations

import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import verify_site_dist  # noqa: E402


def test_verify_dist_passes_valid_tree(tmp_path: Path) -> None:
    (tmp_path / "_astro").mkdir()
    (tmp_path / "_astro" / "app.css").write_text("body { color: #111; }", encoding="utf-8")
    (tmp_path / "evidence").mkdir()
    (tmp_path / "index.html").write_text(
        '<link rel="stylesheet" href="/ticketpulse-platform/_astro/app.css">'
        '<a href="/ticketpulse-platform/evidence/">Evidence</a>',
        encoding="utf-8",
    )
    (tmp_path / "evidence" / "index.html").write_text(
        '<a href="/ticketpulse-platform/">Home</a>',
        encoding="utf-8",
    )
    (tmp_path / "404.html").write_text(
        '<a href="/ticketpulse-platform/">Back</a>',
        encoding="utf-8",
    )

    html_count, ref_count, errors = verify_site_dist.verify_dist(
        tmp_path, "/ticketpulse-platform"
    )
    assert html_count == 3
    assert ref_count == 4
    assert errors == []


def test_verify_dist_fails_without_404(tmp_path: Path) -> None:
    (tmp_path / "index.html").write_text("<h1>Hi</h1>", encoding="utf-8")
    _, _, errors = verify_site_dist.verify_dist(tmp_path, "/ticketpulse-platform")
    assert any("404.html" in e for e in errors)


def test_verify_dist_fails_on_missing_base_prefix(tmp_path: Path) -> None:
    (tmp_path / "index.html").write_text(
        '<link rel="stylesheet" href="/styles.css">', encoding="utf-8"
    )
    (tmp_path / "404.html").write_text("<h1>404</h1>", encoding="utf-8")
    _, _, errors = verify_site_dist.verify_dist(tmp_path, "/ticketpulse-platform")
    assert any("missing base prefix" in e for e in errors)


def test_verify_dist_fails_on_broken_internal_link(tmp_path: Path) -> None:
    (tmp_path / "index.html").write_text(
        '<a href="/ticketpulse-platform/does-not-exist/">Broken</a>', encoding="utf-8"
    )
    (tmp_path / "404.html").write_text("<h1>404</h1>", encoding="utf-8")
    _, _, errors = verify_site_dist.verify_dist(tmp_path, "/ticketpulse-platform")
    assert any("does not resolve" in e for e in errors)
