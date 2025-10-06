.PHONY: help install start stop restart logs clean test

help:
	@echo "🤖 Intelligent Agent System - Available Commands"
	@echo ""
	@echo "  make install    - Install all dependencies"
	@echo "  make start      - Start all services with Docker"
	@echo "  make stop       - Stop all services"
	@echo "  make restart    - Restart all services"
	@echo "  make logs       - View logs"
	@echo "  make clean      - Clean up containers and volumes"
	@echo "  make test       - Run tests"
	@echo "  make dev-backend  - Run backend locally"
	@echo "  make dev-frontend - Run frontend locally"

install:
	@echo "📦 Installing dependencies..."
	cd backend && pip install -r requirements.txt
	cd frontend && npm install
	@echo "✅ Dependencies installed!"

start:
	@echo "🚀 Starting services..."
	docker-compose up -d
	@echo "✅ Services started!"
	@echo "   Frontend: http://localhost:3000"
	@echo "   Backend:  http://localhost:8000"
	@echo "   API Docs: http://localhost:8000/docs"

stop:
	@echo "🛑 Stopping services..."
	docker-compose down
	@echo "✅ Services stopped!"

restart:
	@echo "🔄 Restarting services..."
	docker-compose restart
	@echo "✅ Services restarted!"

logs:
	docker-compose logs -f

clean:
	@echo "🧹 Cleaning up..."
	docker-compose down -v
	rm -rf backend/__pycache__
	rm -rf backend/.pytest_cache
	rm -rf frontend/.next
	rm -rf frontend/node_modules
	@echo "✅ Cleanup complete!"

test:
	@echo "🧪 Running tests..."
	cd backend && python -m pytest
	@echo "✅ Tests complete!"

dev-backend:
	@echo "🐍 Starting backend in development mode..."
	cd backend && uvicorn main:app --reload

dev-frontend:
	@echo "⚛️  Starting frontend in development mode..."
	cd frontend && npm run dev

build:
	@echo "🏗️  Building services..."
	docker-compose build
	@echo "✅ Build complete!"

setup:
	@echo "⚙️  Setting up project..."
	cp .env.example .env
	cp frontend/.env.local.example frontend/.env.local
	@echo "✅ Setup complete! Please edit .env files with your API keys."
