# AGENTS.md — Mandatory Engineering Rules for `ticketpulse-platform`

This repository is the Platform/SRE layer for [TicketPulse](https://github.com/tamjnhhien/ticketpulse). Application code lives in `tamjnhhien/ticketpulse` and MUST NOT be rewritten here.

## Source-of-Truth Precedence

- `docs/MASTER_PROMPT.md` defines the overall phased plan.
- **`docs/AMENDMENTS.md` takes precedence over `docs/MASTER_PROMPT.md` whenever the two differ.**
- Always read both `docs/MASTER_PROMPT.md` and `docs/AMENDMENTS.md` before starting a phase.

## Mandatory Rules

1. **Never fabricate metrics or evidence.** Every number shown on the portal MUST be produced by a real GitHub Actions workflow run and include a valid `run_url` pointing to `https://github.com/tamjnhhien/ticketpulse-platform/actions/runs/<id>`. If no evidence file exists yet, the portal displays "Not measured yet" / "Chưa đo". Never commit fake or placeholder JSON files into `evidence/`.
2. **Three strict evidence labels, never mixed:**
   - `measured`: measured on a real Kubernetes (`kind`) cluster (requires `run_url`, `commit`, `result`, and non-empty `metrics`).
   - `validated`: statically checked or mocked, e.g., AWS Terraform modules (requires `run_url`, `commit`, `result`; `metrics` optional).
   - `documented`: documentation/ADR only (requires `source_url`; MUST NOT include `result`, `metrics`, or `run_url`).
   - Never label the GitHub Pages site as "live" or "production".
3. **One phase, one branch, one Pull Request.** When a phase is complete, open a single PR into `main`, verify CI, and **STOP**. Never self-merge and never start the next phase before the owner merges.
4. **Never weaken checks to make CI green.** No `|| true`, no `continue-on-error: true` on verification steps, and no threshold relaxation without an ADR explaining the trade-off. If blocked twice on the same issue, stop and report the exact error logs.
5. **Pin every dependency version.**
   - GitHub Actions: full 40-char commit SHA with a `# vX.Y.Z` version comment.
   - Container images: immutable `sha256` digest. Never use `:latest`.
   - Helm charts: explicit version.
   - Downloaded CLI binaries (`actionlint`, `zizmor`, `gitleaks`, etc.): pinned version + verified SHA-256 checksum, shared between CI and `make verify`.
6. **Least-privilege workflows.** Default top-level `permissions: contents: read`. Grant higher permissions (e.g., `pages: write`, `id-token: write`, or `contents: write` for the `evidence` branch) only on the specific job that needs them. Never use `pull_request_target`.
7. **Public repository hygiene.** Never commit secrets, company names, internal hostnames, corporate CA certificates/proxies, or personal home directory paths. Before the first commit, verify `git config user.email` uses a GitHub `noreply` address (`24770515+tamjnhhien@users.noreply.github.com`), never a corporate email.
8. **Never ask for or accept tokens/secrets in chat.** The owner authenticates themselves (e.g., `gh auth login` / `gh auth refresh`).
9. **Ask before privileged/external actions:** creating repositories, changing GitHub Settings, creating releases, or opening PRs against `tamjnhhien/ticketpulse`. Never provision real cloud resources.
10. **Language conventions:**
    - Code, commit messages, comments, ADRs, and `README.md`: **English**.
    - Learning guides (`docs/learn/phase-N.md`): **Vietnamese**.
    - Static portal (`site/`): **bilingual Vietnamese and English**.
11. **Architecture Decision Records (ADRs):** Every major technical choice gets a concise ADR under `docs/adr/` covering context, rejected alternatives, and trade-offs.

## Pre-PR Gate & Reporting

Before opening any phase PR, run the self-check skill in `.agents/skills/phase-gate/SKILL.md` and format the PR description using the required template:

```text
PHASE: N
ĐÃ LÀM: ...
NGHIỆM THU: từng tiêu chí → đạt/không đạt → lệnh hoặc run URL
KHÁC VỚI PROMPT: điểm nào, vì sao
CHƯA CHẮC / CHƯA KIỂM: ...
CẦN NGƯỜI DÙNG QUYẾT: ...
```

Never leave `CHƯA CHẮC / CHƯA KIỂM` empty if anything has not been executed and verified against a real environment.
