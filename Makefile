.PHONY: help install setup run test clean docker-build docker-up docker-down

help:
	@echo "AI Newsletter Platform - Available Commands"
	@echo "==========================================="
	@echo "install       - Install dependencies"
	@echo "setup         - Initialize database and seed topics"
	@echo "run           - Run development server"
	@echo "test          - Run tests"
	@echo "clean         - Clean temporary files"
	@echo "docker-build  - Build Docker image"
	@echo "docker-up     - Start Docker containers"
	@echo "docker-down   - Stop Docker containers"
	@echo "topics        - List all topics"
	@echo "gen-daily     - Generate daily newsletters"
	@echo "gen-weekly    - Generate weekly newsletters"

install:
	pip install -r requirements.txt

setup:
	python -m app.cli setup

run:
	uvicorn app.main:app --reload

test:
	pytest tests/ -v

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.log" -delete
	rm -f newsletter.db
	rm -f test.db

docker-build:
	docker-compose build

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f app

topics:
	python -m app.cli list-topics

gen-daily:
	python -m app.cli run-newsletters --frequency daily

gen-weekly:
	python -m app.cli run-newsletters --frequency weekly

gen-sports:
	python -m app.cli generate-newsletter sports

gen-news:
	python -m app.cli generate-newsletter world-news

gen-stocks:
	python -m app.cli generate-newsletter us-stocks
