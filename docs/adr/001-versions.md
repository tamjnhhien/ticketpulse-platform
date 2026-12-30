# ADR-001: Pinned Tooling and Action Versions

- **Status:** Accepted (Phase 0 tools verified; Phase 1+ tools listed as starting references)
- **Date:** 2026-12-29

## Context

`ticketpulse-platform` must produce reproducible static checks, portal builds, and cluster evidence across both local developer machines and GitHub Actions runners. Floating tags (`latest`, `@v4`) introduce silent breakage and supply-chain risk.

## Decision

Pin every tool used in Phase 0 to an explicit release version, verify downloaded CLI binaries by SHA-256 checksum via a single shared script (`scripts/install-tools.sh`), and pin all GitHub Actions to full 40-character commit SHAs.

### Verified Phase 0 Toolchain

| Component | Pinned Version | Verification / Compatibility Notes |
|---|---|---|
| Node.js | `22.23.5` | Matches `astro@7.5.4` engine constraint (`node >= 22.23.4`, `npm >= 9.6.5`). |
| Astro | `7.5.4` | Verified via `npm view astro@7.5.4` and local/CI `npm ci && npm run build`. |
| Python | `3.12` | Runs evidence validator and tests via `uv`. |
| uv | `0.13.9` | Pinned in `astral-sh/setup-uv` and matches local runner environment. |
| actionlint | `v1.7.12` | Downloaded from `rhysd/actionlint` release with pinned SHA-256 per OS/arch. |
| zizmor | `v1.33.1` | Downloaded from `zizmorcore/zizmor` release with pinned SHA-256 per OS/arch. |
| gitleaks | `v8.30.1` | Downloaded from `gitleaks/gitleaks` release with pinned SHA-256 per OS/arch. |

### Verified Phase 0 GitHub Actions (Full Commit SHAs)

| Action | Tag | Commit SHA |
|---|---|---|
| `actions/checkout` | `v7.0.1` | `3d3c42e5aac5ba805825da76410c181273ba90b1` |
| `actions/setup-node` | `v7.2.0` | `8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce` |
| `astral-sh/setup-uv` | `v10.4.2` | `36300bab3f61b84e19f32b6bd26b7897f3c7e951` |
| `actions/upload-pages-artifact` | `v5.0.1` | `184611a949513b20f61dfa428290541c8711cfdf` |
| `actions/deploy-pages` | `v5.0.1` | `368f82528645a54fb793d4d04e342629a3f51346` |

### Reference Starting Versions for Future Phases (Not Yet Compatibility-Verified)

These versions from `docs/MASTER_PROMPT.md` will be verified against each project's compatibility matrix when their phase begins, and this ADR will be updated accordingly:

- Phase 1: `kind v0.33.0` (with the Kubernetes node image listed in its release notes), `Terraform v1.17.3`, `tehcyx/kind v0.13.0`, `Helm v4.3.3`
- Phase 2: `Argo CD v3.6.7`
- Phase 3: `kube-prometheus-stack 96.13.0`, `Loki v3.7.11`, `Tempo v3.1.2`, `OTel Collector v0.167.0`
- Phase 4: `Kyverno v1.20.0`, `External Secrets v3.0.0`, `Vault v2.2.3`, `Trivy v0.77.0`
- Phase 5: `k6 v2.4.0`, `Argo Rollouts v1.11.0`

## Rejected Alternatives

1. **Using floating major tags (`@v4`, `latest`) or third-party wrapper Actions for `actionlint`/`zizmor`/`gitleaks`:** Rejected because wrapper Actions often lag behind or obscure binary versions, making CI diverge from local `make verify`.
2. **Installing via `apt` / `brew` without version pinning:** Rejected because OS package repositories ship different versions between macOS, Ubuntu runners, and local Linux machines.
3. **Calling `actions/configure-pages` inside the `build` job of `pages.yml`:** Removed because `site` and `base: '/ticketpulse-platform'` are fixed in `site/astro.config.mjs`, and `configure-pages` queries the GitHub Pages REST API while the `build` job is intentionally restricted to `permissions: contents: read` (only `deploy` receives `pages: write` and `id-token: write`).

## Trade-offs

- **Pros:** Identical tool versions and SHA-256 verification across local `make verify` and GitHub Actions; zero unexpected lint drift.
- **Cons:** Version bumps require updating checksums in `scripts/install-tools.sh` and this ADR manually (acceptable for a single-maintainer platform repo).
