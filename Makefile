# ============================================================================
# kaggle-boost — Makefile
# ----------------------------------------------------------------------------
# Single entry point. Run `make help` for full list.
#
# Tooling:
#   - uv 0.5+    : Python deps
#   - ruff       : lint + format
#   - mypy strict: types
#   - pytest     : unit tests
# ============================================================================

SHELL := /usr/bin/env bash
.DEFAULT_GOAL := help
UV      ?= uv
PYTHON  ?= python3
KAGGLE  ?= kaggle

REPO_ROOT    := $(shell pwd)
SRC_DIR      := src/kaggle_boost
TESTS_DIR    := tests
SCRIPTS_DIR  := scripts

STREAK_STATE  := ml/streak/state.json
ACH_SNAPSHOT  := ml/cache/achievements_snapshot.json

.PHONY: help install install-kaggle \
        lint format typecheck test test-unit check-all clean \
        streak-login streak-status \
        profile-audit achievements-pull achievements-diff \
        publish-notebook publish-dataset \
        submit submit-dry submit-status \
        plans-today \
        courses-track

help: ## Show this help
	@printf "\n\033[1mkaggle-boost\033[0m — local toolkit to grow a Kaggle profile\n"
	@printf "Tooling: \033[36muv\033[0m + \033[36mruff\033[0m + \033[36mmypy\033[0m + \033[36mpytest\033[0m\n\n"
	@printf "Usage: \033[36mmake <target>\033[0m\n\n"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | \
	  awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-22s\033[0m %s\n", $$1, $$2}'

install: ## Install Python deps via uv
	@printf "\033[36m-> uv sync (Python deps)\033[0m\n"
	$(UV) sync --extra dev
	@printf "\n\033[32m+ dependencies installed\033[0m\n"

install-kaggle: ## Install Kaggle CLI (uses ~/.kaggle/access_token)
	@printf "\033[36m-> uv tool install kaggle\033[0m\n"
	$(UV) tool install kaggle
	@printf "\033[32m+ kaggle CLI installed\033[0m\n"
	@printf "Auth file expected at: \033[36m~/.kaggle/access_token\033[0m (chmod 600)\n"

lint: ## Ruff lint
	@printf "\033[36m-> ruff check src/ tests/ scripts/\033[0m\n"
	$(UV) run ruff check $(SRC_DIR) $(TESTS_DIR) $(SCRIPTS_DIR)

format: ## Ruff format
	@printf "\033[36m-> ruff format src/ tests/ scripts/\033[0m\n"
	$(UV) run ruff format $(SRC_DIR) $(TESTS_DIR) $(SCRIPTS_DIR)

typecheck: ## Mypy strict
	@printf "\033[36m-> mypy --strict src/\033[0m\n"
	$(UV) run mypy $(SRC_DIR)

test: ## Run all tests
	@printf "\033[36m-> pytest\033[0m\n"
	$(UV) run pytest

test-unit: ## Run unit tests only
	@printf "\033[36m-> pytest -m unit\033[0m\n"
	$(UV) run pytest -m unit

check-all: lint typecheck test ## Full CI gate (lint + typecheck + test)
	@printf "\n\033[32m+ all checks passed\033[0m\n"

clean: ## Remove caches (keeps streak state)
	@printf "\033[36m-> cleaning caches\033[0m\n"
	rm -rf .pytest_cache .ruff_cache .mypy_cache
	rm -rf ml/cache/*.json
	@printf "\033[32m+ cleaned\033[0m\n"

streak-login: ## Touch Kaggle session today (for cron / daily streak)
	@printf "\033[36m-> streak-login\033[0m\n"
	$(UV) run python $(SCRIPTS_DIR)/streak_login.py

streak-status: ## Show current login streak length
	@printf "\033[36m-> streak-status\033[0m\n"
	$(UV) run python $(SCRIPTS_DIR)/streak_status.py

profile-audit: ## Pull profile + render Rich table
	@printf "\033[36m-> profile-audit\033[0m\n"
	$(UV) run python $(SCRIPTS_DIR)/profile_audit.py

achievements-pull: ## Snapshot current achievements -> $(ACH_SNAPSHOT)
	@printf "\033[36m-> achievements-pull\033[0m\n"
	$(UV) run python $(SCRIPTS_DIR)/achievements_pull.py

achievements-diff: ## Diff between current and last snapshot
	@printf "\033[36m-> achievements-diff\033[0m\n"
	$(UV) run python $(SCRIPTS_DIR)/achievements_diff.py

publish-notebook: ## Publish notebook from template (NOTEBOOK=<slug>)
	@printf "\033[36m-> publish-notebook\033[0m\n"
	@test -n "$(NOTEBOOK)" || (echo "ERROR: NOTEBOOK=<slug> required" && exit 1)
	$(UV) run python $(SCRIPTS_DIR)/notebooks_publish.py --notebook $(NOTEBOOK)

publish-dataset: ## Publish dataset (DATASET=<slug>)
	@printf "\033[36m-> publish-dataset\033[0m\n"
	@test -n "$(DATASET)" || (echo "ERROR: DATASET=<slug> required" && exit 1)
	$(UV) run python $(SCRIPTS_DIR)/datasets_publish.py --dataset $(DATASET)

submit: ## Submit predictions/submission.csv to COMP=<slug>
	@printf "\033[36m-> submit\033[0m\n"
	@test -n "$(COMP)" || (echo "ERROR: COMP=<slug> required" && exit 1)
	@test -f predictions/submission.csv || (printf "\033[31m-> predictions/submission.csv missing\033[0m\n" && exit 1)
	$(UV) run python $(SCRIPTS_DIR)/competition_submit.py --competition $(COMP)
	@printf "\n\033[32m+ submission uploaded\033[0m\n"

submit-dry: ## Validate submission.csv for COMP=<slug> without uploading
	@printf "\033[36m-> submit-dry (validation only)\033[0m\n"
	@test -n "$(COMP)" || (echo "ERROR: COMP=<slug> required" && exit 1)
	$(UV) run python $(SCRIPTS_DIR)/competition_submit.py --competition $(COMP) --dry-run

submit-status: ## Show last 5 submissions for COMP=<slug>
	@printf "\033[36m-> submit-status\033[0m\n"
	@test -n "$(COMP)" || (echo "ERROR: COMP=<slug> required" && exit 1)
	$(UV) run python $(SCRIPTS_DIR)/competition_submit.py --competition $(COMP) --status

plans-today: ## Show today's recommended actions from PROFILE_PLAN.md
	@printf "\033[36m-> plans-today\033[0m\n"
	$(UV) run python $(SCRIPTS_DIR)/publish_schedule.py

courses-track: ## Update Learn Courses tracker
	@printf "\033[36m-> courses-track\033[0m\n"
	$(UV) run python $(SCRIPTS_DIR)/courses_track.py
