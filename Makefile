.DEFAULT_GOAL := help
.PHONY: help verify tools lint secrets test evidence site dev up smoke load chaos down

UV := uv run --locked

help: ## List targets
	@grep -hE '^[a-z]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-10s %s\n", $$1, $$2}'

verify: lint secrets test evidence site ## Run every check that CI runs

tools:
	@scripts/install-tools.sh

lint: tools ## Lint workflows and shell scripts
	$(UV) .tools/actionlint -color
	$(UV) zizmor --offline --strict-collection .github
	$(UV) shellcheck scripts/*.sh

secrets: tools ## Scan the full git history and the working tree for secrets
	.tools/gitleaks git --no-banner --redact .
	.tools/gitleaks dir --no-banner --redact .

test: ## Test the evidence validator and the site checker
	$(UV) pytest -q

evidence: ## Validate the evidence records in evidence/results
	$(UV) python scripts/validate_evidence.py

site: ## Build the portal and check its internal links
	cd site && npm ci --no-audit --no-fund && npm run build
	$(UV) python scripts/check_site.py site/dist

dev: ## Serve the portal locally with live reload
	cd site && npm ci --no-audit --no-fund && npm run dev

# These fail on purpose, so a script can never mistake a missing step for a passing one.
up smoke down:
	@echo "'make $@' is not implemented yet: Phase 1" >&2; exit 1

# `chaos` comes first: a line starting with `load` is a GNU Make directive.
chaos load:
	@echo "'make $@' is not implemented yet: Phase 5" >&2; exit 1
