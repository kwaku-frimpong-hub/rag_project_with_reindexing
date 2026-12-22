.PHONY: install lint lint-strict

install:
	@test -d .venv || uv venv .venv
	uv sync

clean:
	find . -type d -name "__pycache__" -not -path "./.venv/*" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -not -path "./.venv/*" -exec rm -rf {} +
	find . -name "*.pyc" -not -path "./.venv/*" -delete

lint:
	@status=0; \
	uv run --no-sync flake8 src || status=1; \
	uv run --no-sync mypy src || status=1; \
	exit $$status

lint-strict:
	@status=0; \
	uv run --no-sync flake8 src || status=1; \
	uv run --no-sync mypy --strict src || status=1; \
	exit $$status
