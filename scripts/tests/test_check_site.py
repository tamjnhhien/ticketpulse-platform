import pytest
from check_site import check, main

BASE = "/ticketpulse-platform"


def build(dist, body):
    (dist / "sub").mkdir()
    (dist / "index.html").write_text(body)
    (dist / "404.html").write_text("")
    (dist / "sub" / "index.html").write_text('<h1 id="top">Sub</h1>')
    (dist / "app.css").write_text("")


@pytest.mark.parametrize(
    "ref",
    [f"{BASE}/sub/", f"{BASE}/sub/#top", "sub/", f"{BASE}/app.css", f"https://tamjnhhien.github.io{BASE}/sub/"],
)
def test_accepts_existing_target(tmp_path, ref):
    build(tmp_path, f'<a href="{ref}">x</a>')
    assert check(tmp_path) == (1, [])


@pytest.mark.parametrize("ref", ["/sub/", f"{BASE}/nope/", f"{BASE}/sub/#nope", f"{BASE}/app.js", BASE])
def test_rejects_broken_target(tmp_path, ref):
    build(tmp_path, f'<a href="{ref}">x</a>')
    assert len(check(tmp_path)[1]) == 1


def test_checks_css_urls(tmp_path):
    build(tmp_path, "")
    (tmp_path / "app.css").write_text("a{background:url(/logo.png)}")
    assert len(check(tmp_path)[1]) == 1


def test_ignores_external_links(tmp_path):
    build(tmp_path, '<a href="https://github.com/x">x</a><a href="mailto:a@b.c">y</a>')
    assert check(tmp_path) == (0, [])


def test_fails_without_404_page(tmp_path):
    build(tmp_path, f'<a href="{BASE}/sub/">x</a>')
    assert main([str(tmp_path)]) == 0
    (tmp_path / "404.html").unlink()
    assert main([str(tmp_path)]) == 1
