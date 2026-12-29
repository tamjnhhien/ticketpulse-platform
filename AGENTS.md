# Rules for agents working in this repository

Order of precedence: the owner's latest message, then `docs/AMENDMENTS.md`, then this file, then `docs/MASTER_PROMPT.md`. Read the first two documents before starting a phase.

1. **Never invent numbers.** Every figure on the portal comes from a workflow run and carries its `run_url`. A check without a record is shown as "not measured yet"; never create a placeholder record.
2. **Never mix the three labels.** `measured` ran on a real cluster, `validated` passed static or mocked checks only, `documented` is written down with no result.
3. **One phase, one branch, one pull request.** When the phase is done, stop. Never merge, and never start the next phase unasked.
4. **Never weaken a check to make CI green.** No `|| true` or `continue-on-error` on a check, and no raised threshold without an ADR. After two failed attempts, stop and report the log.
5. **Pin everything.** Actions by full commit SHA with a version comment, images by digest, charts and tools by version, downloaded binaries by SHA-256. Never `latest`.
6. **Least privilege.** Workflows default to `contents: read`; a job that needs more declares it itself. Never use `pull_request_target`.
7. **This repository is public.** No secrets, employer names, internal host names, company CA or proxy settings, or personal paths. Commit only with a GitHub `noreply` address.
8. **Never ask for or accept a token in chat.** The owner runs `gh auth login`.
9. **Ask before** changing repository settings, creating a release, or opening a pull request in `tamjnhhien/ticketpulse`. Never create real cloud resources.
10. **Languages.** Code, commits and README in English; `docs/learn/` in Vietnamese; the portal in both.
11. **Record decisions.** Each significant choice gets a short ADR in `docs/adr/`: context, rejected options, trade-offs.

Before opening a pull request, follow `.agents/skills/phase-gate/SKILL.md`.
