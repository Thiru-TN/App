# Docker Setup

Docker configuration for the News Aggregation App.

## Services

- **PostgreSQL 15**: Database for storing users, articles, and interactions
- **Redis 7**: Cache and message broker for Celery
- **FastAPI Backend**: API server
- **Celery Worker**: Background task processor for RSS ingestion

## Quick Start

1. Make sure Docker and Docker Compose are installed

2. Navigate to the docker directory:
```bash
cd docker
```

3. Start all services:
```bash
docker-compose up -d
```

4. Check service status:
```bash
docker-compose ps
```

5. View logs:
```bash
docker-compose logs -f backend
```

## Useful Commands

### Start services
```bash
docker-compose up -d
```

### Stop services
```bash
docker-compose down
```

### Rebuild services
```bash
docker-compose up -d --build
```

### View logs
```bash
docker-compose logs -f [service_name]
```

### Execute commands in containers
```bash
docker-compose exec backend bash
docker-compose exec postgres psql -U newsapp -d newsapp
```

### Run database migrations
```bash
docker-compose exec backend alembic upgrade head
```

## Environment Variables

Configure environment variables in the `.env` file in the project root.

## Ports

- Backend API: http://localhost:8000
- PostgreSQL: localhost:5432
- Redis: localhost:6379

## Data Persistence

Data is persisted in Docker volumes:
- `postgres_data`: PostgreSQL database
- `redis_data`: Redis data
