# ADR-001: Tool versions and pinning

- **Status:** Accepted
- **Date:** 2026-12-30

## Context

The repository is public and its CI publishes a website. A tool or action that changes without a commit here could break the build or alter what is published.

## Decision

| Tool | Version | Pinned in |
|---|---|---|
| Astro | 7.5.4 | `site/package-lock.json` |
| Node.js | 22.24.0 (Astro needs 22.23.4 or later) | `site/.node-version` |
| uv | 0.11.32 | `ci.yml`, `pages.yml` |
| jsonschema, pytest, zizmor, ShellCheck | see file | `uv.lock` |
| actionlint, Gitleaks | 1.7.12, 8.30.1 | `scripts/install-tools.sh`, with SHA-256 |
| GitHub Actions | full commit SHA | each workflow |

- CI runs the same `make` targets as a developer machine, so versions live in one place.
- Gitleaks runs as a binary instead of its action, so the local and CI scans are identical.
- Cluster tools (kind, Helm, Argo CD and others) are pinned in the phase that first uses them, after checking their compatibility tables. The versions in the master prompt are only a starting point.

## Rejected

- **Version tags for actions.** A tag can be moved to other code; a commit SHA cannot.
- **Dependency caches in CI.** The builds are small, and a workflow that publishes should not restore files written by another run.

## Trade-off

Nothing updates by itself, including security fixes. Versions are reviewed at the start of each phase.
