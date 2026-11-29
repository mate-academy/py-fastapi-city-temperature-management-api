# City Temperature Management API

FastAPI application that stores cities and the history of their temperatures.

## How to run

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.sample .env             # optional, default values work too
alembic upgrade head            # creates the SQLite database
uvicorn main:app --reload
```

Open http://127.0.0.1:8000/docs to try the endpoints.

## Endpoints

| Method | URL | Description |
|---|---|---|
| POST | `/cities/` | Create a city (name must be unique) |
| GET | `/cities/` | List of all cities |
| GET | `/cities/{city_id}` | City details |
| PUT | `/cities/{city_id}` | Update a city |
| DELETE | `/cities/{city_id}` | Delete a city together with its temperature history |
| POST | `/temperatures/update` | Fetch current temperature for every city and save it |
| GET | `/temperatures/` | Temperature history (`skip`, `limit` for pagination) |
| GET | `/temperatures/?city_id={city_id}` | Temperature history of one city |

## Design choices

- **Project structure**: every part of the API is a separate package
  (`city`, `temperature`) with its own `models`, `schemas`, `crud` and
  `router`; shared things live in `database.py`, `dependencies.py` and
  `settings.py`.
- **Async everywhere**: async SQLAlchemy (`aiosqlite` driver) and an async
  `httpx.AsyncClient`. Temperatures for all cities are requested
  concurrently with `asyncio.gather`.
- **Dependency injection**: the database session (`get_db`) and the HTTP
  client (`get_http_client`) are FastAPI dependencies, so they can be
  replaced in tests via `app.dependency_overrides`.
- **Weather source**: [Open-Meteo](https://open-meteo.com/) — free and needs
  no API key. The city name is converted to coordinates with the geocoding
  API, then the current `temperature_2m` is requested.
- **Error handling**: if the weather service fails for one city, the other
  cities are still updated; the response lists `updated` records and
  `failed` cities with the reason. Duplicate city names return 400, unknown
  ids return 404, invalid input returns 422.
- **Migrations**: the database schema is managed with Alembic (async template).

## Assumptions and simplifications

- `date_time` is the moment the API saved the record, stored in UTC.
- The first geocoding result is used for a city name; cities with the same
  name in different countries are not distinguished.
- Deleting a city deletes its temperature history as well.

## Original task

### Task Description

You are required to create a FastAPI application that manages city data and their corresponding temperature data. The application will have two main components (apps):

1. A CRUD (Create, Read, Update, Delete) API for managing city data.
2. An API that fetches current temperature data for all cities in the database and stores this data in the database. This API should also provide a list endpoint to retrieve the history of all temperature data.

### Part 1: City CRUD API

1. Create a new FastAPI application.
2. Define a Pydantic model `City` with the following fields:
    - `id`: a unique identifier for the city.
    - `name`: the name of the city.
    - `additional_info`: any additional information about the city.
3. Implement a SQLite database using SQLAlchemy and create a corresponding `City` table.
4. Implement the following endpoints:
    - `POST /cities`: Create a new city.
    - `GET /cities`: Get a list of all cities.
    - **Optional**: `GET /cities/{city_id}`: Get the details of a specific city.
    - **Optional**: `PUT /cities/{city_id}`: Update the details of a specific city.
    - `DELETE /cities/{city_id}`: Delete a specific city.

### Part 2: Temperature API

1. Define a Pydantic model `Temperature` with the following fields:
    - `id`: a unique identifier for the temperature record.
    - `city_id`: a reference to the city.
    - `date_time`: the date and time when the temperature was recorded.
    - `temperature`: the recorded temperature.
2. Create a corresponding `Temperature` table in the database.
3. Implement an endpoint `POST /temperatures/update` that fetches the current temperature for all cities in the database from an online resource of your choice. Store this data in the `Temperature` table. You should use an async function to fetch the temperature data.
4. Implement the following endpoints:
    - `GET /temperatures`: Get a list of all temperature records.
    - `GET /temperatures/?city_id={city_id}`: Get the temperature records for a specific city.

### Additional Requirements

- Use dependency injection where appropriate.
- Organize your project according to the FastAPI project structure guidelines.

## Evaluation Criteria

Your task will be evaluated based on the following criteria:

- Functionality: Your application should meet all the requirements outlined above.
- Code Quality: Your code should be clean, readable, and well-organized.
- Error Handling: Your application should handle potential errors gracefully.
- Documentation: Your code should be well-documented (README.md).

## Deliverables

Please submit the following:

- The complete source code of your application.
- A README file that includes:
    - Instructions on how to run your application.
    - A brief explanation of your design choices.
    - Any assumptions or simplifications you made.

Good luck!
