# City Temperature Management API

A FastAPI application that manages a list of cities and stores the history of their
current temperatures.

The project has two parts:

1. **City CRUD API** – create, read, update and delete cities.
2. **Temperature API** – fetch the current temperature for every city in the database,
   store it, and expose the full history (optionally filtered by city).

## Tech stack

- Python 3.11+
- FastAPI
- SQLAlchemy 2.0 (async) + SQLite (`aiosqlite`)
- Alembic (migrations)
- Pydantic v2 / pydantic-settings
- httpx (async HTTP client)
- [Open-Meteo](https://open-meteo.com/) as the weather data source (free, no API key)

## Project structure

```
.
├── alembic/                # Alembic environment and migrations
├── alembic.ini
├── city/
│   ├── models.py           # SQLAlchemy models: DBCity, DBTemperature
│   ├── schemas.py          # Pydantic schemas for cities
│   ├── crud.py             # DB access for cities
│   └── router.py           # /cities endpoints
├── temperature/
│   ├── schemas.py          # Pydantic schemas for temperatures
│   ├── crud.py             # DB reads for temperatures
│   ├── service.py          # "update all temperatures" business logic
│   └── router.py           # /temperatures endpoints
├── weather_client.py       # Async client for the Open-Meteo APIs
├── dependencies.py         # Dependency providers (DB session, weather fetcher)
├── database.py             # Async engine, session factory, Base
├── settings.py             # Configuration (pydantic-settings)
├── main.py                 # FastAPI app entry point
└── requirements.txt
```

## How to run

### 1. Clone and create a virtual environment

```bash
git clone <repository-url>
cd py-fastapi-city-temperature-management-api

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure (optional)

Settings are read from environment variables or a `.env` file in the project root.
All of them have defaults, so this step can be skipped.

```env
PROJECT_NAME="City Temperature"
DATABASE_URL="sqlite+aiosqlite:///./city.db"
```

### 3. Apply database migrations

Run from the project root:

```bash
alembic upgrade head
```

This creates `city.db` with the `city` and `temperature` tables.

### 4. Start the server

Run from the project root:

```bash
uvicorn main:app --reload
```

- API: http://127.0.0.1:8000
- Interactive docs (Swagger UI): http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## API overview

### Cities

| Method | Path                | Description                  | Success |
|--------|---------------------|------------------------------|---------|
| POST   | `/cities`           | Create a city                | 201     |
| GET    | `/cities`           | List all cities              | 200     |
| GET    | `/cities/{city_id}` | Get a single city            | 200     |
| PUT    | `/cities/{city_id}` | Update a city                | 200     |
| DELETE | `/cities/{city_id}` | Delete a city                | 204     |

Example request:

```bash
curl -X POST http://127.0.0.1:8000/cities \
  -H "Content-Type: application/json" \
  -d '{"name": "Kyiv", "additional_info": "Capital of Ukraine"}'
```

Errors: `400` if a city with the same name already exists, `404` if the city is not found,
`422` for invalid input.

### Temperatures

| Method | Path                           | Description                                         |
|--------|--------------------------------|-----------------------------------------------------|
| POST   | `/temperatures/update`         | Fetch the current temperature for all cities and store it |
| GET    | `/temperatures`                | List all temperature records                        |
| GET    | `/temperatures?city_id={id}`   | List temperature records for one city               |

`POST /temperatures/update` takes no body. Example response:

```json
{
  "updated": [
    {"id": 1, "city_id": 1, "date_time": "2026-12-05T11:18:49", "temperature": 2.4}
  ],
  "failed": {
    "Nonexistentcity123": "City 'Nonexistentcity123' not found"
  }
}
```

Cities whose temperature could not be fetched do not fail the whole request; they are
reported in `failed`, and the rest are saved.

`GET /temperatures?city_id=999` returns `404` if the city does not exist.

## Design choices

- **Layered structure.** Each module is split into `router` (HTTP), `crud` (database
  access) and, where there is real logic, `service`. The temperature update lives in
  `temperature/service.py`, so the router stays thin.
- **Async end to end.** Async SQLAlchemy with `aiosqlite` for the database and
  `httpx.AsyncClient` for the weather requests. Temperatures for all cities are
  fetched concurrently with `asyncio.gather`.
- **Partial failure tolerance.** `asyncio.gather(..., return_exceptions=True)` means one
  unknown city or a failed request does not prevent the other cities from being updated.
- **Dependency injection.** The DB session (`get_db`) and the weather fetcher
  (`get_weather_fetcher`) are injected with `Depends`. The fetcher can be replaced with
  `app.dependency_overrides`, so the update logic can be tested without real network calls.
- **Separate schemas for input and output.** `CityCreate`, `CityUpdate` and `City`
  (and `Temperature` for responses) keep request and response contracts independent
  of the database models.
- **Alembic for schema changes** instead of `create_all`, so the schema is versioned.
  `render_as_batch=True` is enabled because SQLite has limited `ALTER TABLE` support.
- **Temperature history.** Every `POST /temperatures/update` call adds new rows
  instead of overwriting old ones, so the table is a time series.

## Assumptions and simplifications

- **Weather source.** Open-Meteo is used: the city name is geocoded with the Open-Meteo
  Geocoding API, then the current temperature (`temperature_2m`, in °C) is requested
  from the Forecast API. The service is free for non-commercial use under fair-use
  limits and requires attribution (CC BY 4.0): *Weather data by
  [Open-Meteo.com](https://open-meteo.com/)*.
- **Ambiguous city names.** Geocoding takes the first match. Cities that share a
  name with another place may be resolved to the wrong coordinates. A more precise
  version would store latitude/longitude on the city.
- **Unique names.** City names are unique (case-sensitive comparison in SQLite).
- **Time zone.** `date_time` is generated on the server in UTC. SQLite does not store
  time zone information, so values are returned without an offset.
- **`additional_info` is optional** and limited to 255 characters.
- **No authentication, pagination or rate limiting.** The task does not require them.
- **SQLite** is used for simplicity. Switching to another database mostly means
  changing `DATABASE_URL` and installing the matching async driver.

## Useful commands

```bash
# Create a new migration after changing models
alembic revision --autogenerate -m "describe the change"

# Apply migrations
alembic upgrade head

# Roll back the last migration
alembic downgrade -1
```