.PHONY: help dev test test-backend test-client lint lint-fix check-db clean
.PHONY: vision-check vision-train

PYTHON ?= $(if $(BITE_PYTHON),$(BITE_PYTHON),$(shell if [ -x backend/.venv/bin/python ]; then echo $(CURDIR)/backend/.venv/bin/python; elif [ -x .venv/bin/python ]; then echo $(CURDIR)/.venv/bin/python; else command -v python3; fi))

VISION_PYTHON ?= $(CURDIR)/.local/ml-venv/bin/python
VISION_DATA ?= .local/vision-data
VISION_LABELS ?= .local/vision-labels.json
VISION_WEIGHTS ?= .local/mobilenet_v3_large.pth
VISION_WORK ?= .local/vision-training
VISION_OUTPUT ?= .local/vision-model
VISION_UNKNOWN ?=
VISION_VERSION ?=

help:
	@echo "NTHU BITE — Developer Commands"
	@echo "--------------------------------------------------"
	@echo "  make dev          Start FastAPI backend (8000) and Expo web client (8081)"
	@echo "  make test         Run full test suite: DB check, Pytest, Typecheck, ESLint"
	@echo "  make test-backend Run backend Pytest suite only"
	@echo "  make test-client  Run client TypeScript typecheck and ESLint only"
	@echo "  make lint         Run backend ruff and client ESLint checks"
	@echo "  make lint-fix     Automatically fix lint issues across backend and client"
	@echo "  make check-db     Verify SQLite database integrity, schema revision, FKs"
	@echo "  make clean        Clean temporary caches, logs, and artifacts"
	@echo "  make vision-check Audit local food photos without torch"
	@echo "  make vision-train Embed, train, evaluate and export (separate CPU environment)"
	@echo "--------------------------------------------------"

dev:
	@BITE_PYTHON="$(PYTHON)" ./scripts/dev.sh

test:
	@BITE_PYTHON="$(PYTHON)" ./scripts/test.sh

test-backend:
	@cd backend && "$(PYTHON)" -m pytest

test-client:
	@cd apps/client && npm run typecheck && npm run lint

lint:
	@echo "Checking backend with Ruff..."
	@$(PYTHON) -m ruff check backend/
	@echo "Checking client with ESLint..."
	@cd apps/client && npm run lint

lint-fix:
	@echo "Fixing backend with Ruff..."
	@$(PYTHON) -m ruff check --fix backend/
	@echo "Fixing client with ESLint..."
	@cd apps/client && npx eslint --fix app src

check-db:
	@$(PYTHON) scripts/database_check.py

vision-check:
	@"$(PYTHON)" -m ml.bite_vision.check_dataset --data "$(VISION_DATA)"

# Requires existing local weights and labels. Never installs packages or downloads weights.
vision-train:
	@test -n "$(VISION_VERSION)" || (echo "Set VISION_VERSION to the model release name"; exit 1)
	@"$(VISION_PYTHON)" -m ml.bite_vision.check_dataset --data "$(VISION_DATA)"
	@"$(VISION_PYTHON)" -m ml.bite_vision.embed --data "$(VISION_DATA)" \
		--labels "$(VISION_LABELS)" --weights "$(VISION_WEIGHTS)" \
		--output "$(VISION_WORK)/embeddings.npz" $(if $(VISION_UNKNOWN),--unknown "$(VISION_UNKNOWN)")
	@"$(VISION_PYTHON)" -m ml.bite_vision.train_head \
		--embeddings "$(VISION_WORK)/embeddings.npz" --output "$(VISION_WORK)/head.npz"
	@"$(VISION_PYTHON)" -m ml.bite_vision.evaluate \
		--embeddings "$(VISION_WORK)/embeddings.npz" --head "$(VISION_WORK)/head.npz" \
		--output "$(VISION_WORK)/metrics.json"
	@"$(VISION_PYTHON)" -m ml.bite_vision.export --weights "$(VISION_WEIGHTS)" \
		--head "$(VISION_WORK)/head.npz" --metrics "$(VISION_WORK)/metrics.json" \
		--output "$(VISION_OUTPUT)" --model-version "$(VISION_VERSION)"

clean:
	@echo "Cleaning temporary files and caches..."
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@rm -rf .pytest_cache .ruff_cache backend/.pytest_cache backend/.ruff_cache *.log promo-video/.thumbnails promo-video/.hyperframes
	@echo "Clean complete."
