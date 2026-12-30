.PHONY: tools verify up smoke load chaos down

TOOLS_BIN_DIR ?= .tools/bin
SITE_BASE     ?= /ticketpulse-platform

tools:
	@TOOLS_BIN_DIR="$(TOOLS_BIN_DIR)" ./scripts/install-tools.sh

verify: tools
	@echo "==> 1/6 actionlint"
	"$(TOOLS_BIN_DIR)/actionlint"
	@echo "==> 2/6 zizmor"
	"$(TOOLS_BIN_DIR)/zizmor" --offline .github/workflows
	@echo "==> 3/6 gitleaks (full git history)"
	"$(TOOLS_BIN_DIR)/gitleaks" git --verbose --redact --no-banner .
	@echo "==> 4/6 Astro portal build"
	npm --prefix site ci --no-audit --no-fund
	npm --prefix site run build
	@echo "==> 5/6 dist internal links and assets check"
	uv run --project scripts --locked python scripts/verify_site_dist.py site/dist --base "$(SITE_BASE)"
	@echo "==> 6/6 evidence validation & full test suite"
	uv run --project scripts --locked python scripts/validate_evidence.py evidence
	uv run --project scripts --locked pytest -v scripts/tests

up:
	@echo "up: chưa có, thuộc Phase 1" >&2
	@exit 1

smoke:
	@echo "smoke: chưa có, thuộc Phase 1" >&2
	@exit 1

down:
	@echo "down: chưa có, thuộc Phase 1" >&2
	@exit 1

load:
	@echo "load: chưa có, thuộc Phase 5" >&2
	@exit 1

chaos:
	@echo "chaos: chưa có, thuộc Phase 5" >&2
	@exit 1
