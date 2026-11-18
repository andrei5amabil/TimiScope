# TimiScope API

## Setup & Run

```bash
uv sync
uv run alembic upgrade head
uv run python -m app.db.seed
uv run fastapi dev src/app/main.py --host 0.0.0.0 --port 8000
```

## Tests & Schema Check

```bash
uv run alembic check
uv run pytest
```
