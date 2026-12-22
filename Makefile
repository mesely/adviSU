# Everyday commands. Only Docker is needed on the machine.
DEV = docker compose -f docker-compose.yml -f docker-compose.dev.yml

.DEFAULT_GOAL := help
.PHONY: help dev up down logs test test-api test-web test-mobile retrieval-cache board-export board-import

help: ## List the commands
	@grep -hE '^[a-z-]+:.*##' $(MAKEFILE_LIST) | awk -F ':.*## ' '{printf "  make %-16s %s\n", $$1, $$2}'

.env:
	cp .env.example .env
	@echo "Created .env from .env.example. Sign in as admin / admin to open /scrum."

dev: .env ## Start everything with live reload: web on :5173, API on :8000
	$(DEV) up --build

up: .env ## Start the production-like stack (built images, nginx)
	docker compose up --build

down: ## Stop everything; data stays in the volumes
	$(DEV) down

logs: ## Follow the logs
	$(DEV) logs -f

test: test-api test-web ## Run the API and web tests

test-api: .env ## Python tests
	$(DEV) run --build --rm --no-deps -w /workspace backend pytest -q -p no:cacheprovider

test-web: .env ## Web tests, type check and production build
	$(DEV) run --build --rm --no-deps frontend sh -c "npm ci --no-audit --no-fund --prefer-offline && npm test && npm run typecheck && npm run build"

test-mobile: .env ## Flutter analysis and tests (downloads a large image the first time)
	$(DEV) --profile mobile run --rm mobile

retrieval-cache: .env ## Encode the corpus for dense retrieval; once, and after a corpus change
	$(DEV) run --build --rm --no-deps backend python -m retrieval_lab.build_cache --model e5_small --device cpu

board-export: .env ## Write the live /scrum board to data/project/board.json
	$(DEV) run --build --rm backend python scripts/board_sync.py export

board-import: .env ## Replace the live board with data/project/board.json
	$(DEV) run --build --rm backend python scripts/board_sync.py import --yes
