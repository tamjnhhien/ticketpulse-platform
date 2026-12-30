#!/usr/bin/env python3
"""Verify that built Astro static output resolves every internal link and asset
to a real file under the configured GitHub Pages base path, and includes 404.html.
"""

from __future__ import annotations

import argparse
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

SKIP_SCHEMES = ("http:", "https:", "mailto:", "tel:", "data:", "javascript:")
CSS_URL_RE = re.compile(r"url\(\s*(['\"]?)(?P<target>[^)'\"\s]+)\1\s*\)")


class LinkExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.refs: list[tuple[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        if tag in ("a", "link", "area") and attr_map.get("href"):
            self.refs.append((f"<{tag} href>", attr_map["href"] or ""))
        if tag in ("script", "img", "source", "iframe", "video", "audio") and attr_map.get("src"):
            self.refs.append((f"<{tag} src>", attr_map["src"] or ""))


def normalize_base(base: str) -> str:
    cleaned = "/" + base.strip("/")
    return "" if cleaned == "/" else cleaned


def resolve_internal_path(dist_dir: Path, base: str, ref: str, source_file: Path) -> Path | None:
    parsed = urlsplit(ref)
    raw_path = parsed.path
    if not raw_path:
        return None

    if raw_path.startswith("/"):
        if base:
            if raw_path == base:
                rel_path = ""
            elif raw_path.startswith(base + "/"):
                rel_path = raw_path[len(base) + 1 :]
            else:
                return None
        else:
            rel_path = raw_path.lstrip("/")
        candidate = (dist_dir / rel_path).resolve()
    else:
        candidate = (source_file.parent / raw_path).resolve()

    try:
        candidate.relative_to(dist_dir.resolve())
    except ValueError:
        return None

    if candidate.is_file():
        return candidate
    if candidate.is_dir() and (candidate / "index.html").is_file():
        return candidate / "index.html"
    if not candidate.suffix and candidate.with_suffix(".html").is_file():
        return candidate.with_suffix(".html")
    return None


def verify_dist(dist_dir: Path, base: str) -> tuple[int, int, list[str]]:
    norm_base = normalize_base(base)
    errors: list[str] = []

    if not dist_dir.is_dir():
        return 0, 0, [f"dist directory does not exist: {dist_dir}"]

    for required_file in ("index.html", "404.html"):
        if not (dist_dir / required_file).is_file():
            errors.append(f"Missing required page: {dist_dir / required_file}")

    html_files = sorted(dist_dir.rglob("*.html"))
    css_files = sorted(dist_dir.rglob("*.css"))
    checked_refs = 0

    for html_file in html_files:
        parser = LinkExtractor()
        parser.feed(html_file.read_text(encoding="utf-8"))
        for kind, ref in parser.refs:
            stripped = ref.strip()
            if not stripped or stripped.startswith("#") or stripped.startswith(SKIP_SCHEMES):
                continue
            if stripped.startswith("//"):
                continue
            checked_refs += 1
            if stripped.startswith("/") and norm_base and not (
                stripped == norm_base or stripped.startswith(norm_base + "/")
            ):
                errors.append(
                    f"{html_file.relative_to(dist_dir)}: {kind}='{stripped}' "
                    f"is missing base prefix '{norm_base}/'"
                )
                continue
            resolved = resolve_internal_path(dist_dir, norm_base, stripped, html_file)
            if resolved is None:
                errors.append(
                    f"{html_file.relative_to(dist_dir)}: {kind}='{stripped}' "
                    f"does not resolve to a file in {dist_dir}"
                )

    for css_file in css_files:
        text = css_file.read_text(encoding="utf-8")
        for match in CSS_URL_RE.finditer(text):
            target = match.group("target").strip()
            if not target or target.startswith("#") or target.startswith(SKIP_SCHEMES):
                continue
            checked_refs += 1
            resolved = resolve_internal_path(dist_dir, norm_base, target, css_file)
            if resolved is None:
                errors.append(
                    f"{css_file.relative_to(dist_dir)}: url('{target}') "
                    f"does not resolve to a file in {dist_dir}"
                )

    return len(html_files), checked_refs, errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify internal links, assets, base path, and 404.html in site/dist."
    )
    parser.add_argument("dist_dir", type=Path, help="Path to built dist directory.")
    parser.add_argument(
        "--base",
        default="/ticketpulse-platform",
        help="Expected GitHub Pages base path (default: /ticketpulse-platform).",
    )
    args = parser.parse_args(argv)

    html_count, ref_count, errors = verify_dist(args.dist_dir, args.base)
    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        print(
            f"Site dist verification failed: {len(errors)} error(s) across "
            f"{html_count} HTML file(s) and {ref_count} internal reference(s).",
            file=sys.stderr,
        )
        return 1

    print(
        f"Site dist verification passed: {html_count} HTML file(s), "
        f"{ref_count} internal link/asset reference(s), 404.html present, "
        f"base='{normalize_base(args.base)}'."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
