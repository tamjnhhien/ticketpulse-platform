# ticketpulse-platform

Platform and SRE repository for operating [TicketPulse](https://github.com/tamjnhhien/ticketpulse) on Kubernetes (`kind`) with Terraform, Helm, Argo CD, observability, security policies, chaos drills, and automated evidence publishing.

**Evidence portal (static GitHub Pages):** https://tamjnhhien.github.io/ticketpulse-platform/

> **Important:** GitHub Pages serves static files only. This portal is an **evidence showcase** displaying outputs captured by GitHub Actions runs on ephemeral `kind` clusters (with links to each workflow run). It is **not** a live or production environment.

## Architecture

```mermaid
flowchart TD
  A[tamjnhhien/ticketpulse<br/>build, scan, push images] -->|immutable sha256 digest| B[ghcr.io]
  C[tamjnhhien/ticketpulse-platform<br/>Terraform, Helm, Argo CD] --> D[kind cluster<br/>GitHub Actions or local machine]
  B --> D
  D --> E[Smoke, k6, chaos, restore drills]
  E -->|JSON evidence + run_url| F[evidence branch]
  F --> G[Astro static build]
  G --> H[GitHub Pages portal]
```

## Evidence Status Labels

The portal strictly separates three verification levels and never mixes them:

| Label | Meaning | Required Fields |
|---|---|---|
| `measured` | Measured on a real Kubernetes (`kind`) cluster | `run_url`, `commit`, `result`, non-empty `metrics` |
| `validated` | Statically checked or mocked (e.g., AWS Terraform modules, never applied) | `run_url`, `commit`, `result` (`metrics` optional) |
| `documented` | Documented design, ADR, or limitation only | `source_url` (no `result` or `metrics`) |

When no evidence JSON file exists for a check yet, the portal renders **"Not measured yet" / "Chưa đo"** — no placeholder JSON files are committed.

## Repository Layout

```text
AGENTS.md                            Mandatory engineering & AI governance rules
.agents/skills/phase-gate/SKILL.md   Pre-PR verification checklist
.github/workflows/
  ci.yml                             Static checks, secret scan, evidence & site verification
  pages.yml                          Astro static build & GitHub Pages deployment
evidence/schema.json                 Conditional JSON Schema for evidence artifacts
scripts/                             Pinned tool installer, evidence validator, dist verifier, tests
site/                                Bilingual (VI/EN) Astro static portal
docs/
  MASTER_PROMPT.md                   Original phased specification
  AMENDMENTS.md                      Approved amendments (takes precedence over MASTER_PROMPT.md)
  adr/                               Architecture Decision Records
  learn/                             Vietnamese learning guides per phase
Makefile                             make verify | up | smoke | load | chaos | down
```

## Quick Verification (Phase 0)

Requires `bash`, `curl`, `uv`, `node` (`>= 22.23.4`), and `npm`:

```bash
make verify
```

`make verify` installs the exact pinned versions of `actionlint`, `zizmor`, and `gitleaks` (verifying SHA-256 checksums), runs workflow lint/security checks and full-history secret scanning, validates `evidence/` and runs Python unit tests, builds the Astro portal, and checks that every internal link and asset in `site/dist/` resolves to a real file under `/ticketpulse-platform/`.

## Phase Roadmap

- **Phase 0 (current):** Repository foundation, evidence contract, CI security gates, minimal bilingual Astro portal on GitHub Pages.
- **Phase 1:** Terraform multi-node `kind` cluster, Helm chart for TicketPulse + dependencies, end-to-end smoke test.
- **Phase 2:** Argo CD app-of-apps GitOps, drift & rollback measurements.
- **Phase 3:** Prometheus, Alertmanager, Grafana, Loki, OpenTelemetry Collector, Tempo, burn-rate SLO alerts.
- **Phase 4:** Kyverno policies, default-deny NetworkPolicies, Vault + External Secrets Operator.
- **Phase 5:** k6 load tests, HPA + Argo Rollouts canary, chaos drills & blameless postmortem, Postgres restore drill (RTO/RPO).
- **Phase 6:** Validated AWS Terraform modules (`terraform test` with mocks, never applied), cost table, Ansible + Molecule Linux hardening.
- **Phase 7:** Full evidence portal, real-data DORA metrics, Lighthouse >= 90 mobile.
