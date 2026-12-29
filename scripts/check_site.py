"""Check that every internal link and asset in the built site exists under the base path.

Usage: python scripts/check_site.py site/dist
"""

import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

ORIGIN = "https://tamjnhhien.github.io"
BASE = "/ticketpulse-platform/"
CSS_URL = re.compile(r"url\(\s*['\"]?([^'\")]+)['\"]?\s*\)")


class Page(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.refs: list[str] = []
        self.ids: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        for name, value in attrs:
            if not value:
                continue
            if name == "id":
                self.ids.add(value)
            elif name in ("href", "src"):
                self.refs.append(value)
            elif name == "srcset":
                self.refs += [part.split()[0] for part in value.split(",") if part.strip()]
            elif name == "style":
                self.refs += CSS_URL.findall(value)


def target_file(dist: Path, path: str) -> Path | None:
    """The file GitHub Pages would serve, or None."""
    candidate = dist / unquote(path.removeprefix(BASE))
    if path.endswith("/"):
        candidate /= "index.html"
    return candidate if candidate.is_file() else None


def check(dist: Path) -> tuple[int, list[str]]:
    pages: dict[Path, Page] = {}
    for file in sorted(dist.rglob("*.html")):
        pages[file] = Page()
        pages[file].feed(file.read_text(encoding="utf-8"))

    refs = [(file, ref) for file, page in pages.items() for ref in page.refs]
    for file in sorted(dist.rglob("*.css")):
        refs += [(file, ref) for ref in CSS_URL.findall(file.read_text(encoding="utf-8"))]

    checked, errors = 0, []
    for file, ref in refs:
        relative = file.relative_to(dist).as_posix().removesuffix("index.html")
        url = urlsplit(urljoin(ORIGIN + BASE + relative, ref))
        if url.scheme not in ("http", "https") or f"{url.scheme}://{url.netloc}" != ORIGIN:
            continue
        checked += 1
        where = f"{file.relative_to(dist)}: {ref}"
        if not url.path.startswith(BASE):
            errors.append(f"{where} is outside {BASE}")
            continue
        target = target_file(dist, url.path)
        if target is None:
            errors.append(f"{where} does not exist")
        elif url.fragment and target in pages and unquote(url.fragment) not in pages[target].ids:
            errors.append(f"{where} points to a missing anchor")
    return checked, errors


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    dist = Path(argv[0])
    missing = [name for name in ("index.html", "404.html") if not (dist / name).is_file()]
    if missing:
        print(f"error: {dist} has no {', '.join(missing)}", file=sys.stderr)
        return 1
    checked, errors = check(dist)
    for message in errors:
        print(message, file=sys.stderr)
    print(f"site: {checked} internal references, {len(errors)} broken")
    return 1 if errors or not checked else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
