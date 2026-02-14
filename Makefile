SHELL := /bin/zsh

.PHONY: up down backend frontend test migrate seed

up:
	docker compose up -d

down:
	docker compose down

backend:
	cd backend && uvicorn app.main:app --reload --port 8000

frontend:
	cd frontend && npm run dev

test:
	cd backend && pytest -q

migrate:
	cd backend && alembic upgrade head

seed:
	cd backend && python scripts/seed_demo.py
