.PHONY: help dev build test lint docker-up docker-down migrate seed

help:
	@echo "Nexora AI - Development Commands"
	@echo ""
	@echo "make dev          - Start development servers"
	@echo "make build        - Build all applications"
	@echo "make test         - Run all tests"
	@echo "make lint         - Lint all code"
	@echo "make docker-up    - Start Docker services"
	@echo "make docker-down  - Stop Docker services"
	@echo "make migrate      - Run database migrations"
	@echo "make seed         - Seed demo data"

dev:
	npm run dev

build:
	npm run build

test:
	npm run test

lint:
	npm run lint

docker-up:
	docker compose up -d

docker-down:
	docker compose down

migrate:
	cd apps/api && alembic upgrade head

seed:
	cd apps/api && python scripts/seed.py
