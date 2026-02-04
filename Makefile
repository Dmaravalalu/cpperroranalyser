# Makefile for C++ Error Analysis System
# Provides convenient commands for development

.PHONY: help setup install-backend install-frontend generate-dataset balance-dataset train-model test-backend test-frontend run-backend run-frontend docker-build docker-up docker-down clean

# Default target
help:
	@echo "C++ Error Analysis System - Available Commands"
	@echo ""
	@echo "Setup:"
	@echo "  make setup              - Run automated setup script"
	@echo "  make install-backend    - Install backend dependencies"
	@echo "  make install-frontend   - Install frontend dependencies"
	@echo ""
	@echo "Dataset:"
	@echo "  make generate-dataset   - Generate synthetic dataset"
	@echo "  make balance-dataset    - Balance and split dataset"
	@echo ""
	@echo "Model:"
	@echo "  make train-model        - Train the model (requires GPU)"
	@echo ""
	@echo "Testing:"
	@echo "  make test-backend       - Run backend tests"
	@echo "  make test-frontend      - Run frontend tests"
	@echo ""
	@echo "Development:"
	@echo "  make run-backend        - Start backend server"
	@echo "  make run-frontend       - Start frontend server"
	@echo ""
	@echo "Docker:"
	@echo "  make docker-build       - Build Docker images"
	@echo "  make docker-up          - Start containers"
	@echo "  make docker-down        - Stop containers"
	@echo ""
	@echo "Cleanup:"
	@echo "  make clean              - Clean temporary files"

# Setup
setup:
	python setup.py

install-backend:
	cd backend && python -m venv venv && venv/Scripts/activate && pip install -r requirements.txt

install-frontend:
	cd frontend && npm install

# Dataset
generate-dataset:
	cd backend && python src/dataset_generator.py

balance-dataset:
	cd backend && python src/dataset_balancer.py

# Model
train-model:
	cd backend && python src/train_model.py

# Testing
test-backend:
	cd backend && pytest tests/ -v

test-frontend:
	cd frontend && npm test

# Development
run-backend:
	cd backend && uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

run-frontend:
	cd frontend && npm start

# Docker
docker-build:
	docker-compose build

docker-up:
	docker-compose up

docker-down:
	docker-compose down

# Cleanup
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name ".coverage" -delete
