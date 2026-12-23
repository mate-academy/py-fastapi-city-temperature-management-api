# City Temperature Management API

FastAPI service for managing cities and recording their current temperatures in SQLite via SQLAlchemy ORM.

## Setup and Run

1. Create and activate .venv, install astapi uvicorn sqlalchemy pydantic httpx.
2. Run python -m uvicorn app.main:app --reload.
3. Open [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

## Design Decisions

- Modular layout under pp/ (database.py, models.py, schemas.py, crud.py, weather.py, main.py).
- get_db dependency manages per-request SQLAlchemy sessions.
- Async fetching via httpx.AsyncClient and syncio.gather against Open-Meteo (POST /temperatures/update).
- Cascade delete removes child Temperature records when a City is deleted.

## Assumptions and Simplifications

- Open-Meteo is used without an API key and picks the first geocoding match for city.name.
- Cities without a match or with network errors are skipped during batch updates.
- Local city_temperature.db is not committed.
