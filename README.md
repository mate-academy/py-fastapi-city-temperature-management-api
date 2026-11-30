# City Temperature Management API

FastAPI application that manages cities and stores their current temperature,
fetched from the free [Open-Meteo](https://open-meteo.com/) API (no API key needed).

## How to run

```bash
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
uvicorn main:app --reload
```

Open http://127.0.0.1:8000/docs for interactive documentation.
The SQLite database `city_temperature.db` is created automatically on first start.

## Endpoints

### Cities
- `POST /cities/` — create a city (400 if the name already exists)
- `GET /cities/` — list cities (`skip`, `limit`)
- `GET /cities/{city_id}` — get one city (404 if missing)
- `PUT /cities/{city_id}` — update a city (404 if missing)
- `DELETE /cities/{city_id}` — delete a city and its temperature history (204)

### Temperatures
- `POST /temperatures/update` — fetch the current temperature for all cities and store it
- `GET /temperatures/` — list all temperature records (newest first)
- `GET /temperatures/?city_id={city_id}` — records for one city (404 if the city doesn't exist)

## Design choices

- **Two apps, one folder each** (`city/`, `temperature/`), each with its own
  `models`, `schemas`, `crud` and `router`, following the FastAPI
  "bigger applications" structure. `main.py` only wires the routers together.
- **Dependency injection**: `get_db` provides a database session per request;
  `get_city_or_404` loads a city and handles the 404 in one place.
- **Async fetching**: `temperature/service.py` uses `httpx.AsyncClient` and
  `asyncio.gather`, so all cities are fetched concurrently instead of one by one.
- **Error handling**: one failing city does not break the whole update. The
  response lists which cities failed; if every city fails, the endpoint returns 502.
- Deleting a city also deletes its temperature records (ORM cascade).

## Assumptions and simplifications

- The city is located by its name through the Open-Meteo geocoding API (first match).
  Ambiguous names (e.g. "Paris") use the most relevant result.
- Temperatures are in °C, timestamps are stored in UTC.
- The database layer is synchronous SQLAlchemy; only the external HTTP calls are async.
  For a small SQLite app this keeps the code simple.
- No authentication and no migrations (tables are created on startup).
