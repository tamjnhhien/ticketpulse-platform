---
name: phase-gate
description: Pre-PR verification checklist for every phase of ticketpulse-platform. Run all gates before opening a phase Pull Request.
---

# Phase Gate — Pre-PR Self-Verification Procedure

Run this checklist in order before pushing and opening a Pull Request for Phase `N`. Stop immediately if any check fails; do not weaken checks (`|| true`, `continue-on-error`) to bypass failures.

## 1. Repository & Git Hygiene

- Verify current branch is a phase branch (never `main`), e.g., `phase-0/bootstrap`.
- Verify `git config user.email` is a GitHub `noreply` email (never a corporate email).
- Inspect `git status` and `git diff --stat`:
  - No secrets, `.env` files, corporate hostnames, CA bundles, or absolute personal paths (`/Users/...`, `/home/...`).
  - No fake or placeholder evidence JSON files under `evidence/`. Test fixtures live under `scripts/tests/fixtures/`.
  - Changes strictly belong to Phase `N` (no premature Phase `N+1` work).

## 2. Supply-Chain & Workflow Hygiene

- Every `uses:` in `.github/workflows/*.yml` is pinned to a full 40-character commit SHA with a `# vX.Y.Z` comment.
- Top-level `permissions:` is `contents: read` (elevated permissions appear only on the specific job that needs them).
- No `pull_request_target`, no `|| true`, and no `continue-on-error: true` on verification steps.
- Every downloaded CLI binary is version-pinned and SHA-256 verified, using the exact same version in CI and `make verify`.
- Calling workflows and `workflow_call` targets do not share the same `concurrency.group`.

## 3. Local Automated Verification

Run the repository verification entry point:

```bash
make verify
```

Confirm all of the following pass with exit code `0`:
1. `actionlint` passes with zero warnings/errors.
2. `zizmor` passes with zero findings.
3. `gitleaks` full git history scan reports zero leaks.
4. `uv run scripts/validate_evidence.py` validates `evidence/` (prints `0 files` when empty) and `uv run pytest scripts/tests` passes all positive and negative test cases (including invalid `captured_at` format, missing/foreign `run_url`, wrong status fields).
5. `site/` builds cleanly (`npm run build`) and the `dist/` verifier confirms every internal link and asset resolves to a real file under `/ticketpulse-platform/`.
6. Unimplemented `Makefile` targets exit non-zero and state which phase implements them.

## 4. Documentation & Learning Artifacts

- `docs/AMENDMENTS.md` and `docs/MASTER_PROMPT.md` requirements for Phase `N` are satisfied (with `docs/AMENDMENTS.md` taking precedence).
- Any major technical or version choice is documented in `docs/adr/`.
- `docs/learn/phase-N.md` exists in Vietnamese and includes all 5 required sections:
  1. Why each tool is needed (with an everyday analogy and what breaks without it).
  2. Architecture/flow diagram of the phase.
  3. 5–8 hands-on commands with expected output and how to read it.
  4. One "break it and fix it" exercise (symptom, tiered hints, solution inside `<details>`).
  5. 5 interview questions answered in both Vietnamese and English using only real repository facts/metrics.

## 5. Pull Request Report & Stop

Open a single PR against `main` containing the mandatory report block:

```text
PHASE: N
ĐÃ LÀM: ...
NGHIỆM THU: từng tiêu chí → đạt/không đạt → lệnh hoặc run URL
KHÁC VỚI PROMPT: điểm nào, vì sao
CHƯA CHẮC / CHƯA KIỂM: ...
CẦN NGƯỜI DÙNG QUYẾT: ...
```

- Paste real command outputs requested by the owner / phase acceptance criteria.
- Wait for GitHub Actions CI on the PR to finish and record the run URL.
- **Stop.** Do not merge the PR and do not begin Phase `N+1`.
