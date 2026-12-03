# City Temperature Management API

A FastAPI application that manages cities and stores their current temperatures.

- **City CRUD API** for creating, reading, updating and deleting cities.
- **Temperature API** that fetches the current temperature of every stored city from
  [Open-Meteo](https://open-meteo.com/) (free, no API key required) and keeps the history.

Data is stored in SQLite through SQLAlchemy (async), and schema changes are managed with Alembic.

## Project structure

```
.
├── app/
│   ├── main.py                # FastAPI app and router registration
│   ├── database.py            # Engine, session factory, Base, get_db dependency
│   ├── models.py              # SQLAlchemy ORM models: City, Temperature
│   ├── schemas.py             # Pydantic models: CityCreate, City, Temperature
│   ├── weather.py             # Async client for the Open-Meteo APIs
│   └── routers/
│       ├── cities.py          # /cities endpoints
│       └── temperatures.py    # /temperatures endpoints
├── alembic/                   # Database migrations
├── alembic.ini
├── requirements.txt
└── README.md
```

## Setup and running

Developed and tested with Python 3.14.

```bash
# 1. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Create or upgrade the database schema (creates app.db)
alembic upgrade head

# 4. Start the server (run from the project root)
uvicorn app.main:app --reload
```

Interactive API docs are available at <http://127.0.0.1:8000/docs>.

Run all commands from the project root: the database path `./app.db` is relative to the
working directory.

## Endpoints

### Cities

| Method   | Path              | Description                                | Success | Errors   |
|----------|-------------------|--------------------------------------------|---------|----------|
| `POST`   | `/cities`         | Create a city                              | 201     | 422      |
| `GET`    | `/cities`         | List all cities                            | 200     |          |
| `GET`    | `/cities/{id}`    | Get one city                               | 200     | 404      |
| `PUT`    | `/cities/{id}`    | Replace a city's `name` and `additional_info` | 200  | 404, 422 |
| `DELETE` | `/cities/{id}`    | Delete a city and its temperature records  | 204     | 404      |

Request body for `POST` and `PUT`:

```json
{"name": "Kyiv", "additional_info": "Capital of Ukraine"}
```

`name` is required (1–100 characters, surrounding whitespace is stripped).
`additional_info` is optional (max 255 characters).

### Temperatures

| Method | Path                              | Description                                         | Success | Errors   |
|--------|-----------------------------------|-----------------------------------------------------|---------|----------|
| `POST` | `/temperatures/update`            | Fetch current temperatures for all cities and store them | 200 | 404, 502 |
| `GET`  | `/temperatures`                   | List all temperature records (history)              | 200     |          |
| `GET`  | `/temperatures?city_id={id}`      | List the records of one city (`/temperatures/?city_id={id}` also works) | 200 | 404 |

Example:

```bash
curl -X POST http://127.0.0.1:8000/cities -H "Content-Type: application/json" -d '{"name": "London"}'
curl -X POST http://127.0.0.1:8000/temperatures/update
curl "http://127.0.0.1:8000/temperatures?city_id=1"
```

## Error handling

| Situation                                              | Response                       |
|--------------------------------------------------------|--------------------------------|
| City id does not exist (get, update, delete, filter)   | `404` with a `detail` message  |
| Invalid body (e.g. empty name, too long values)        | `422` from Pydantic validation |
| `POST /temperatures/update` with no cities in the DB   | `404`                          |
| Open-Meteo unreachable, timed out, or returned bad data| `502` with a `detail` message  |
| A city name Open-Meteo cannot resolve                  | Skipped; a warning is logged  |

## Design choices

- **Small, layered structure.** Routers handle HTTP, `schemas.py` defines the API contract,
  `models.py` defines the tables, and `weather.py` holds the external API calls.
- **Dependency injection.** `get_db` provides a session per request. `get_city_or_404` is a
  dependency that loads the city from the path and returns 404 when it is missing, so the
  three city endpoints share that logic.
- **Async throughout.** The database is accessed with `aiosqlite`, and the weather requests
  use `httpx.AsyncClient`.
- **Two Open-Meteo calls per city.** Open-Meteo's forecast endpoint takes coordinates, not
  names, so each city is first geocoded from its name, then its current `temperature_2m` is
  requested. Neither call needs an API key.
- **Failures.** An unresolvable city is skipped, so one bad name does not block the others.
  If the upstream API fails, the router returns `502` and nothing is saved, so the history
  never contains partial results.
- **Migrations with Alembic.** The schema is created and versioned through migrations, not
  `create_all`, so future schema changes can be applied safely to an existing database.

## Assumptions and simplifications

- The city name is the only thing used to look up its temperature. If a name is ambiguous
  (e.g. "Springfield"), Open-Meteo's best match is used. A city whose name matches nothing is
  skipped and does not get a record.
- `PUT /cities/{id}` replaces the whole resource: a `name` is required, and omitting
  `additional_info` clears it.
- Deleting a city also deletes its temperature history (done in code, since SQLite does not
  enforce foreign keys by default).
- Temperatures are stored in Celsius, as returned by Open-Meteo's default settings.
- `date_time` is set by the database when the record is saved (UTC, `CURRENT_TIMESTAMP`).
- `POST /temperatures/update` makes two HTTP requests per city, one after another. This is
  fine for a small number of cities; for large datasets, the requests should run concurrently
  and the geocoding results should be cached or stored on the city.
- No authentication or rate limiting is implemented, and there is no automated test suite.
- The SQLite database file `app.db` lives in the project root and is not meant for production.
