---
name: phase-gate
description: Self-check to run before opening or updating a phase pull request in ticketpulse-platform.
---

# Phase gate

1. Run `make verify`. It must exit 0. Keep the output for the pull request.
2. Go through the acceptance criteria of the phase in `docs/MASTER_PROMPT.md`, as changed by `docs/AMENDMENTS.md`. For each one, name the command or run URL that proves it. "Should work" is not proof.
3. For every new check, break the thing it guards once and confirm that the check fails. Then restore it.
4. Read the full diff for work e-mail addresses, employer names, personal paths, unpinned versions, and `|| true` or `continue-on-error`.
5. Confirm that `git log --format=%ae origin/main..` lists only GitHub `noreply` addresses.
6. Add `docs/learn/phase-N.md` with its five parts. Run every command in it and paste the real output.
7. Update the phase states in `site/src/data/plan.ts`.
8. Fill in the pull request template. "CHƯA CHẮC / CHƯA KIỂM" must list everything that did not really run.
9. Stop and wait for review.
