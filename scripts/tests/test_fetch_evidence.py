from __future__ import annotations

import os
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
FETCH_SCRIPT = REPO_ROOT / "scripts" / "fetch-evidence.sh"


def _git(cwd: Path, *args: str) -> None:
    env = {
        **os.environ,
        "GIT_AUTHOR_NAME": "Test User",
        "GIT_AUTHOR_EMAIL": "test@users.noreply.github.com",
        "GIT_COMMITTER_NAME": "Test User",
        "GIT_COMMITTER_EMAIL": "test@users.noreply.github.com",
    }
    subprocess.run(["git", *args], cwd=cwd, env=env, check=True, capture_output=True, text=True)


def _init_bare_repo_with_main(tmp_path: Path) -> tuple[Path, Path]:
    bare = tmp_path / "remote.git"
    work = tmp_path / "work"
    bare.mkdir()
    work.mkdir()
    _git(bare, "init", "--bare", "-b", "main")
    _git(work, "init", "-b", "main")
    _git(work, "remote", "add", "origin", str(bare))
    (work / "README.md").write_text("# test\n", encoding="utf-8")
    _git(work, "add", "README.md")
    _git(work, "commit", "-m", "init main")
    _git(work, "push", "-u", "origin", "main")
    return bare, work


def test_fetch_evidence_missing_branch_exits_zero(tmp_path: Path) -> None:
    bare, work = _init_bare_repo_with_main(tmp_path)
    dest = tmp_path / "out"
    res = subprocess.run(
        [str(FETCH_SCRIPT), str(dest), str(bare)],
        cwd=work,
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0, f"stderr: {res.stderr}\nstdout: {res.stdout}"
    assert dest.is_dir()
    assert list(dest.glob("*.json")) == []


def test_fetch_evidence_copies_root_json_files(tmp_path: Path) -> None:
    bare, work = _init_bare_repo_with_main(tmp_path)
    _git(work, "checkout", "--orphan", "evidence")
    _git(work, "rm", "-rf", ".")
    (work / "smoke-e2e-flow.json").write_text('{"id": "smoke-e2e-flow"}\n', encoding="utf-8")
    _git(work, "add", "smoke-e2e-flow.json")
    _git(work, "commit", "-m", "add smoke evidence")
    _git(work, "push", "origin", "evidence")
    _git(work, "checkout", "main")

    dest = tmp_path / "out"
    res = subprocess.run(
        [str(FETCH_SCRIPT), str(dest), str(bare)],
        cwd=work,
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0, f"stderr: {res.stderr}\nstdout: {res.stdout}"
    fetched = dest / "smoke-e2e-flow.json"
    assert fetched.is_file()
    assert '"smoke-e2e-flow"' in fetched.read_text(encoding="utf-8")


def test_fetch_evidence_copies_root_json_files_via_origin_remote(tmp_path: Path) -> None:
    bare, work = _init_bare_repo_with_main(tmp_path)
    _git(work, "checkout", "--orphan", "evidence")
    _git(work, "rm", "-rf", ".")
    (work / "smoke-e2e-flow.json").write_text('{"id": "smoke-e2e-flow"}\n', encoding="utf-8")
    _git(work, "add", "smoke-e2e-flow.json")
    _git(work, "commit", "-m", "add smoke evidence")
    _git(work, "push", "origin", "evidence")
    _git(work, "checkout", "main")

    dest = tmp_path / "out-origin"
    res = subprocess.run(
        [str(FETCH_SCRIPT), str(dest), "origin"],
        cwd=work,
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0, f"stderr: {res.stderr}\nstdout: {res.stdout}"
    fetched = dest / "smoke-e2e-flow.json"
    assert fetched.is_file()
    assert '"smoke-e2e-flow"' in fetched.read_text(encoding="utf-8")


def test_fetch_evidence_existing_branch_without_json_fails(tmp_path: Path) -> None:
    bare, work = _init_bare_repo_with_main(tmp_path)
    _git(work, "checkout", "--orphan", "evidence")
    _git(work, "rm", "-rf", ".")
    (work / "README.txt").write_text("no json here\n", encoding="utf-8")
    _git(work, "add", "README.txt")
    _git(work, "commit", "-m", "empty evidence branch")
    _git(work, "push", "origin", "evidence")
    _git(work, "checkout", "main")

    dest = tmp_path / "out"
    res = subprocess.run(
        [str(FETCH_SCRIPT), str(dest), str(bare)],
        cwd=work,
        capture_output=True,
        text=True,
    )
    assert res.returncode != 0, "Expected non-zero exit when evidence branch has no JSON files"


def test_fetch_evidence_broken_remote_fails(tmp_path: Path) -> None:
    _, work = _init_bare_repo_with_main(tmp_path)
    dest = tmp_path / "out"
    broken_remote = tmp_path / "does-not-exist.git"
    res = subprocess.run(
        [str(FETCH_SCRIPT), str(dest), str(broken_remote)],
        cwd=work,
        capture_output=True,
        text=True,
    )
    assert res.returncode != 0, "Expected non-zero exit on broken remote"
