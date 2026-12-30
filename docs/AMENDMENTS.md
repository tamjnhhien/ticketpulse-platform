# Amendments to Master Prompt

> **Precedence rule:** Whenever this file (`docs/AMENDMENTS.md`) differs from `docs/MASTER_PROMPT.md`, **`docs/AMENDMENTS.md` takes precedence**. This rule is also enforced in `AGENTS.md`.

Approved by repository owner (`tamjnhhien`) on 2026-12-29 before starting Phase 0.

---

## A. Applied immediately in Phase 0

1. **Bootstrap order:** The initial commit on `main` contains only a short `README.md` and `LICENSE` (MIT). After creating the public repository, pause briefly so the owner can enable **Settings → Pages → Source: GitHub Actions** before continuing Phase 0 on a feature branch.
2. **GitHub token `workflow` permission check:** Verify `gh` authentication has `workflow` write access (`gh auth status` / app installation permissions). If missing, ask the owner to run `gh auth refresh -s workflow` themselves; never ask for or accept tokens in chat.
3. **Conditional evidence schema & strict validator rules:**
   - `measured`: requires `run_url`, `commit`, `result`, and `metrics` with at least 1 item (`minItems: 1`).
   - `validated`: requires `run_url`, `commit`, `result`; `metrics` is optional.
   - `documented`: requires `source_url`; **MUST NOT** contain `result`, `metrics`, or `run_url`.
   - `run_url` MUST only accept GitHub Actions run URLs belonging to this exact repository (`https://github.com/tamjnhhien/ticketpulse-platform/actions/runs/<numeric-id>`).
   - Enable strict format checking for `captured_at`: `jsonschema` ignores `"format"` by default, so the validator MUST pass `FormatChecker()` and include a negative test with an invalid date/timestamp.
   - Reject non-standard JSON numeric constants (`NaN`, `Infinity`, `-Infinity`) via `json.loads(..., parse_constant=...)`.
   - Enforce that each record's `id` matches its filename stem (`<id>.json`).
   - Never silently drop evidence in the portal build: fail the Astro build if any record has an `id` not in `EVIDENCE_CATALOG` or if two records share the same `id`.
4. **"Not measured yet" ("Chưa đo") is derived, not a schema status:**
   - The portal derives "Not measured yet" / "Chưa đo" when **no evidence JSON file exists** for an item.
   - Never create fake or placeholder JSON files inside `evidence/`.
   - Store test fixtures under `scripts/tests/fixtures/`, never inside `evidence/`.
   - When zero evidence JSON files exist, the validator MUST succeed (exit 0) and explicitly print `"0 files"`.
5. **`evidence` branch layout & `pages.yml` requirements:**
   - **Fixed `evidence` branch layout:** Every evidence file `<id>.json` lives directly at the **root** of the `evidence` branch (not inside a subdirectory). `scripts/fetch-evidence.sh` fetches root `<id>.json` files into the gitignored `evidence/results/` directory.
   - Missing `evidence` branch (`git ls-remote --exit-code` exit `2`) exits `0` with an empty `evidence/results/`; any other git/remote error fails with that non-zero exit code; an existing `evidence` branch containing **zero** root `*.json` files fails with exit `1`.
   - In Phase 0, `pages.yml` triggers on `push` to `main`, `workflow_dispatch`, and `workflow_call`. Add an explicit `TODO` comment: when `e2e.yml` invokes `pages.yml` via `workflow_call` in Phase 1, remove the `push` trigger so a single commit does not deploy twice.
   - Calling workflows (`e2e.yml`) and the called workflow (`pages.yml`) MUST NOT share the same `concurrency.group`, otherwise they block or cancel each other.
   - Do **not** call `actions/configure-pages` in the `build` job (`base` is hardcoded in `site/astro.config.mjs`, and `build` stays restricted to `permissions: contents: read`). `pages: write` and `id-token: write` permissions MUST be scoped solely to the `deploy` job.
6. **Unimplemented Makefile targets:** Targets not yet implemented (`up`, `smoke`, `load`, `chaos`, `down`) MUST print `"chưa có, thuộc Phase N"` and exit with a **non-zero** status code.
7. **Pinned CI security/lint tools with SHA-256 verification & locked `uv`:** `actionlint`, `zizmor`, and `gitleaks` MUST be version-pinned; downloaded binaries MUST be verified against pinned SHA-256 checksums. CI and `make verify` MUST use the exact same pinned versions (via `scripts/install-tools.sh`) and both MUST run Python via `uv run --locked` so any `uv.lock` drift fails immediately.
8. **Static site verification & 404 page:**
   - Include a dedicated `404` page.
   - Verify that every internal link and asset in `site/dist/` resolves to an actual file under base path `/ticketpulse-platform/` — not just a string grep for the base path.
9. **Branch protection for `main`:**
   - Require Pull Requests and passing CI checks, with **required approvals = 0** (single-maintainer repo; GitHub does not allow self-approval), and block force pushes.
   - List the exact CI check job names in the Phase 0 PR description so the owner can enable them after CI runs for the first time.

---

## B. Recorded for upcoming phases (not implemented in Phase 0)

10. **Phase 1 — `ticket-worker` `startupProbe`:** `waitFor` in `services/ticket-worker/cmd/ticket-worker/main.go` runs sequentially for Postgres and then RabbitMQ, up to 2 minutes each, so port `8082` may not open for ~4 minutes. Configure `startupProbe` to allow at least **270 seconds**.
11. **Phase 1 — `ticket-worker` graceful shutdown:** `shutdownTimeout` in code is `60s`, so set `terminationGracePeriodSeconds: 75` (Kubernetes default `30s` is insufficient).
12. **Phase 1 — `web-ui` Nginx ConfigMap:** Use full Kubernetes cluster FQDNs for **both** upstreams resolved via Nginx `resolver`: `order-service.<ns>.svc.cluster.local:8080` and `ticket-worker.<ns>.svc.cluster.local:8082`, keeping `security-headers.conf` intact.
13. **Phase 3 — Order reservation SLO (`503`):** HTTP `503 Service Unavailable` caused by waiting > 5s on the per-event Redis lock **COUNTS AS AN ERROR**, because real users are rejected. Never exclude `503` to make SLO numbers look better.
14. **Phase 3 & 5 — `409 Conflict` ambiguity:** HTTP `409` has two meanings in `order-service`: sold-out tickets (expected business behavior) vs. optimistic locking conflict after 3 retries (system rejection). Server HTTP metrics cannot distinguish the two; `k6` scripts MUST parse the RFC 7807 `detail` field and report both separately. Document this limitation in the SLO ADR.
15. **Phase 5 — Load test event creation:** `order-service` exposes no `POST /api/v1/events` endpoint. Load tests MUST insert dedicated high-capacity events directly via SQL into PostgreSQL.
