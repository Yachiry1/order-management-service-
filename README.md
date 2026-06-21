# Order Service

FastAPI service for managing clients, products, and orders. Orders retain the product price at the time of purchase and support the `new`, `paid`, and `cancelled` statuses.

## Local development

Requirements: Python 3.11+ and [uv](https://docs.astral.sh/uv/).

```powershell
uv sync
Copy-Item .env.example .env
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

The API documentation is available at <http://127.0.0.1:8000/docs>.

The default `.env` uses SQLite:

```env
DATABASE_URL=sqlite:///./order_service.db
```

## Docker and PostgreSQL

Requirements: Docker Desktop with Docker Compose v2.

```powershell
docker compose up --build
```

This starts FastAPI at <http://localhost:8000/docs> and PostgreSQL in the `db` service. The API container applies Alembic migrations before starting.

To stop the environment:

```powershell
docker compose down
```

To remove PostgreSQL data as well:

```powershell
docker compose down -v
```

## Tests

```powershell
uv run pytest -q
```

## Database migrations

Create a migration after changing SQLAlchemy models:

```powershell
uv run alembic revision --autogenerate -m "describe change"
uv run alembic upgrade head
```

Check the current revision:

```powershell
uv run alembic current
```

## Project structure

```text
app/routers/   HTTP endpoints
app/services/  Business logic and database operations
app/models.py  SQLAlchemy models
app/schemas.py Pydantic request and response schemas
alembic/       Database migrations
```
