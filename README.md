# City Temperature Management API

A FastAPI application with two small apps:

- **`city`** – CRUD API for managing cities.
- **`temperature`** – fetches the current temperature for every city in the database from an online resource ([Open-Meteo](https://open-meteo.com/), no API key required), stores it, and exposes the history of all recorded temperatures.

The whole stack is asynchronous: FastAPI, SQLAlchemy 2.x (`AsyncSession`) with `aiosqlite`, and `httpx.AsyncClient` for outgoing HTTP requests.

## Tech stack

| Purpose | Tool |
|---|---|
| Web framework | FastAPI |
| ORM / DB | SQLAlchemy 2.x (async) + SQLite (`aiosqlite`) |
| Migrations | Alembic |
| Validation / settings | Pydantic, `pydantic-settings` |
| HTTP client | `httpx` (async) |
| Weather data | Open-Meteo Geocoding + Forecast APIs |

## Project structure

```
.
├── alembic/                  # migration environment and versions
├── city/
│   ├── models.py             # SQLAlchemy model (DBCity)
│   ├── schemas.py            # Pydantic schemas (CityCreate, CityRead)
│   ├── crud.py               # database access for cities
│   └── router.py             # /cities endpoints
├── temperature/
│   ├── models.py             # SQLAlchemy model (DBTemperature)
│   ├── schemas.py            # Pydantic schema (TemperatureRead)
│   ├── crud.py               # database access for temperatures
│   ├── service.py            # calls to the external weather API
│   └── router.py             # /temperatures endpoints
├── database.py               # async engine, session factory, declarative Base
├── dependencies.py           # DI: DB session and HTTP client
├── settings.py               # configuration (env / .env)
├── main.py                   # application entry point
├── alembic.ini
└── requirements.txt
```

## How to run

Requires **Python 3.11+** (SQLAlchemy 2.1 does not support older versions).

1. **Clone the repository and create a virtual environment**

   ```bash
   git clone -b develop https://github.com/AndriiHomeniuk1/py-fastapi-city-temperature-management-api.git
   cd py-fastapi-city-temperature-management-api
   python -m venv .venv
   ```

   Activate it:

   - Linux / macOS: `source .venv/bin/activate`
   - Windows (PowerShell): `.venv\Scripts\Activate.ps1`

2. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Apply database migrations** (creates the SQLite file and both tables)

   ```bash
   alembic upgrade head
   ```

4. **Start the server**

   ```bash
   fastapi dev main.py
   ```

   or, alternatively:

   ```bash
   uvicorn main:app --reload
   ```

5. **Open the interactive documentation**

   - Swagger UI: <http://127.0.0.1:8000/docs>
   - ReDoc: <http://127.0.0.1:8000/redoc>

### Configuration

Settings are read from environment variables or an optional `.env` file in the project root. All of them have defaults, so no configuration is required to run the project.

| Variable | Default | Description |
|---|---|---|
| `PROJECT_NAME` | `FastAPI city temperature management api` | Title shown in the API docs |
| `DATABASE_URL` | `sqlite+aiosqlite:///./city_temperature.db` | Async SQLAlchemy database URL |

The same `DATABASE_URL` is used by the application and by Alembic (`alembic/env.py` takes it from `settings.py`).

### Quick usage example

```bash
# 1. add cities
curl -X POST http://127.0.0.1:8000/cities \
     -H "Content-Type: application/json" \
     -d '{"name": "Kyiv", "additional_info": "Capital of Ukraine"}'

# 2. fetch and store current temperatures for all cities
curl -X POST http://127.0.0.1:8000/temperatures/update

# 3. read the history
curl "http://127.0.0.1:8000/temperatures"
curl "http://127.0.0.1:8000/temperatures?city_id=1"
```

## API endpoints

### Cities

| Method | Path | Description | Success | Errors |
|---|---|---|---|---|
| `POST` | `/cities` | Create a city | `201` | `409` name already exists, `422` invalid body |
| `GET` | `/cities` | List all cities | `200` | – |
| `GET` | `/cities/{city_id}` | Get one city | `200` | `404` |
| `PUT` | `/cities/{city_id}` | Replace a city's data | `200` | `404`, `409` name already exists, `422` |
| `DELETE` | `/cities/{city_id}` | Delete a city (and its temperature records) | `204` | `404` |

### Temperatures

| Method | Path | Description | Success | Errors |
|---|---|---|---|---|
| `POST` | `/temperatures/update` | Fetch current temperature for **all** cities and store it | `201` (returns created records) | `404` no cities in DB, `502` no temperature could be fetched |
| `GET` | `/temperatures` | List all temperature records, newest first | `200` | – |
| `GET` | `/temperatures?city_id={id}` | List records of one city, newest first | `200` | `404` city does not exist |

## Design choices

**Project layout.** The code is split by domain (`city/`, `temperature/`), and each domain has the same layers: `models` (DB), `schemas` (API contract), `crud` (database access), `router` (HTTP). Code shared by both apps (engine, session, settings, DI helpers) lives in the project root. Routers contain no SQL, `crud` contains no HTTP concepts (it returns `None` / `False` and the router decides on `404`), and the external API calls are isolated in `temperature/service.py`.

**Separate SQLAlchemy models and Pydantic schemas.** SQLAlchemy models describe how data is stored, Pydantic schemas describe what enters and leaves the API (e.g. the client never sends an `id`). Names are validated at the API boundary (1–255 characters, surrounding whitespace stripped).

**Fully async.** `AsyncSession` + `aiosqlite` for the database and `httpx.AsyncClient` for the weather API. Temperatures for all cities are requested **concurrently** with `asyncio.gather`, so `POST /temperatures/update` takes about as long as the slowest single request instead of the sum of all of them.

**Dependency injection.** The DB session (`DBSession`) and the HTTP client (`HTTPXClient`) are provided through FastAPI `Depends` (see `dependencies.py`) and are closed automatically after each request. Only routers use these aliases; `crud` and `service` receive plain `AsyncSession` / `httpx.AsyncClient` arguments, so they do not depend on FastAPI and are easy to test.

**Alembic instead of `create_all`.** The schema is versioned with migrations (`alembic upgrade head`). The database URL is taken from `settings.py`, so there is a single source of truth.

**Referential integrity.** `temperatures.city_id` is a foreign key with `ON DELETE CASCADE`, so deleting a city also deletes its temperature history. SQLite does not enforce foreign keys by default, therefore `PRAGMA foreign_keys=ON` is enabled for every connection in `database.py`. `temperatures.city_id` is indexed because records are filtered by it.

**Unique city names, enforced by the database.** `cities.name` has a unique constraint. Duplicates are handled by catching `IntegrityError`, rolling back the session and returning `409 Conflict` instead of doing a "check, then insert" (which would still be racy under concurrent requests).

**Temperature history is append-only.** Every call to `POST /temperatures/update` **inserts** a new record per city instead of overwriting the previous one, because the task asks for the *history* of temperature data. `date_time` is set in Python in UTC.

**Weather provider.** Open-Meteo is free and needs no API key. It works with coordinates, so for every city two requests are made: geocoding (name → latitude/longitude), then current weather (`temperature_2m`).

**Graceful handling of external failures.** One failing city does not break the whole update:

- a city that cannot be geocoded, or whose request fails or times out, is skipped and logged (`logging`);
- the remaining cities are still stored and returned;
- only if **no** temperature could be fetched, the endpoint answers `502 Bad Gateway` (the upstream service is the problem, not the client).

**Response codes.** `201` for created resources, `204` for delete without body, `404` for missing resources, `409` for conflicts, `502` for upstream failures. Empty collections are a valid `200 []`; `GET /temperatures?city_id=` returns `404` only if the city itself does not exist.

## Assumptions and simplifications

- **`POST /temperatures/update` takes no input.** As the task states, it updates *all* cities that are in the database. If the database has no cities it returns `404` with a hint to add cities first.
- **"Update" means "refresh the data", not an SQL `UPDATE`.** Each call adds new rows so that `GET /temperatures` can return a history.
- **Partial results are accepted.** If some cities fail, the others are saved and the failed ones are only logged; calling the endpoint again retries all cities. The response does not list the skipped cities.
- **Geocoding takes the first match** (`count=1`). Ambiguous names (e.g. several cities with the same name in different countries) may resolve to an unexpected one. Country is not stored, so it cannot be used to disambiguate.
- **Temperatures are in °C**, the Open-Meteo default.
- **City names are unique** (case-sensitive comparison as done by SQLite's default collation).
- **`PUT` is a full replacement.** It expects the same body as `POST /cities`. Partial updates (`PATCH`) are not implemented because the task does not require them.
- **Time zones.** `date_time` is generated in UTC. SQLite has no native time zone support, so values are stored without an offset.
- **Endpoint paths have no trailing slash** (`/cities`, `/temperatures?city_id=1`). A request to `/temperatures/?city_id=1` is redirected to the canonical path by FastAPI.
- **Not included for simplicity:** authentication, pagination of lists, rate limiting or a concurrency cap for the weather requests (fine for a small number of cities), caching of coordinates, and automated tests.
- SQLite is used as required by the task. The code is not tied to it, so another database can be used by changing `DATABASE_URL` (and installing a matching async driver). The `PRAGMA` listener in `database.py` is SQLite-specific.
