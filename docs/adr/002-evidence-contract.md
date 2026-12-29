# ADR-002: Evidence contract

- **Status:** Accepted
- **Date:** 2026-12-30

## Context

GitHub Pages serves static files, so the portal cannot query a cluster. Readers still need to tell a measured number from a claim.

## Decision

- A result is a JSON file that matches `evidence/schema.json` and is named after its `id`.
- Required fields depend on `status`: a measurement needs its run, commit, environment and at least one metric; a document needs a source and may not carry a result.
- CI writes records to the `evidence` branch. `main` holds no results, so nobody can add one in an ordinary pull request.
- The build fails on an invalid record, a duplicate id, or a record that no page would show.
- "Not measured yet" means that no record exists. It is not a status.

## Rejected

- **Committing results to `main`.** Every run would add a commit and trigger CI again.
- **Reading workflow artifacts at build time.** Artifacts expire, and the history would go with them.

## Trade-off

The schema proves that a run is cited, not that the run produced the number. Someone with write access could still forge a record; the link lets a reader check it.
