.PHONY: install run lint fmt test clean

install:
	poetry install

run:
	poetry run camera-service --config configs/profile.yaml

lint:
	poetry run ruff check src tests
	poetry run black --check src tests

fmt:
	poetry run black src tests

test:
	poetry run pytest

clean:
	rm -rf .pytest_cache
