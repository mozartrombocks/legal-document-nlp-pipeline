# Makefile for Legal Document NLP Pipeline
# Windows users: Install GNU Make or use PowerShell/bash

.PHONY: help build dev prod test clean logs stop

help:
	@echo "Legal Document NLP Pipeline - Available Commands"
	@echo ""
	@echo "Development:"
	@echo "  make dev        - Start development environment with hot reload"
	@echo "  make test       - Run tests"
	@echo ""
	@echo "Production:"
	@echo "  make prod       - Start production environment"
	@echo ""
	@echo "Container Management:"
	@echo "  make build      - Build development image"
	@echo "  make logs       - View live logs"
	@echo "  make stop       - Stop all containers"
	@echo "  make clean      - Remove containers and volumes"
	@echo ""

dev:
	docker-compose -f docker-compose.dev.yml up --build

prod:
	docker-compose -f docker-compose.prod.yml up -d

build:
	docker-compose -f docker-compose.dev.yml build

test:
	docker-compose -f docker-compose.dev.yml exec legal-nlp-dev pytest

logs:
	docker-compose -f docker-compose.dev.yml logs -f

stop:
	docker-compose -f docker-compose.dev.yml down

clean:
	docker-compose -f docker-compose.dev.yml down -v
	docker system prune -a --volumes -f

shell:
	docker-compose -f docker-compose.dev.yml exec legal-nlp-dev bash

install:
	pip install -r requirements.txt

lint:
	docker-compose -f docker-compose.dev.yml exec legal-nlp-dev python -m pylint src/

format:
	docker-compose -f docker-compose.dev.yml exec legal-nlp-dev python -m black src/ tests/
