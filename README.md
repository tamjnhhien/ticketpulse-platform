# ticketpulse-platform

The platform and SRE layer for [TicketPulse](https://github.com/tamjnhhien/ticketpulse), a ticketing application with three services. This repository runs it on Kubernetes, breaks it on purpose, and publishes what was measured.

**Portal:** https://tamjnhhien.github.io/ticketpulse-platform/

> The portal is a static page, not a running system. Clusters exist only while GitHub Actions runs.

## Status

Phase 0 is in progress: repository, CI, evidence contract and portal. No cluster exists yet, so every check reads "not measured yet".

## How it fits together

```mermaid
flowchart TD
  A[ticketpulse: build, scan, push images] --> B[Images on ghcr.io]
  C[This repository: Terraform, Helm, Argo CD] --> D[Temporary kind cluster in GitHub Actions]
  B --> D
  D --> E[Smoke, load, chaos and restore checks]
  E -->|JSON with run URL| F[evidence branch]
  F --> G[Portal on GitHub Pages]
```

The cluster parts are planned; see the phases on the portal.

## Run the checks

You need Git, Make, [uv](https://docs.astral.sh/uv/) and Node.js 22.23.4 or later, on Linux or an Apple silicon Mac.

```sh
git clone https://github.com/tamjnhhien/ticketpulse-platform
cd ticketpulse-platform
make verify   # everything CI runs
make dev      # portal with live reload
```

## Documentation

- [Rules for agents](AGENTS.md)
- [Decisions](docs/adr/)
- [Learning notes, in Vietnamese](docs/learn/)
- [Project brief](docs/MASTER_PROMPT.md) and its [amendments](docs/AMENDMENTS.md), in Vietnamese

## Licence

[MIT](LICENSE)
