# City Temperature Management API

A FastAPI application that manages cities and stores their temperature history.
Temperatures are fetched asynchronously from [WeatherAPI.com](https://www.weatherapi.com/)
for all cities in the database and saved as historical records.

## Tech stack

- FastAPI
- SQLAlchemy 2.0 (async) + aiosqlite (SQLite)
- Alembic (async template) for migrations
- Pydantic v2 + pydantic-settings
- httpx (async HTTP client)

## How to run

1. Clone the repository and create a virtual environment:

   ```bash
   python3 -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. Get a free API key at [weatherapi.com](https://www.weatherapi.com/signup.aspx).

3. Create a `.env` file from the example and put your key there:

   ```bash
   cp .env.example .env
   ```

   ```env
   WEATHER_API_KEY=your_key_here
   # optional, defaults to SQLite:
   # DATABASE_URL=sqlite+aiosqlite:///./temperature.db
   ```

4. Apply migrations:

   ```bash
   alembic upgrade head
   ```

5. Start the server from the project root:

   ```bash
   uvicorn src.main:app --reload
   ```

6. Open the interactive docs: http://127.0.0.1:8000/docs

## Endpoints

### Cities

| Method | URL                  | Description                          |
|--------|----------------------|--------------------------------------|
| POST   | `/cities`            | Create a city (201, 400 if name exists) |
| GET    | `/cities`            | List cities (`skip`, `limit` query params) |
| GET    | `/cities/{city_id}`  | Get a city (404 if not found)        |
| PUT    | `/cities/{city_id}`  | Replace a city (404 / 400)           |
| DELETE | `/cities/{city_id}`  | Delete a city and its temperatures (404) |

### Temperatures

| Method | URL                             | Description                                   |
|--------|---------------------------------|-----------------------------------------------|
| POST   | `/temperatures/update`          | Fetch current temperature for all cities and store it |
| GET    | `/temperatures`                 | List all temperature records                  |
| GET    | `/temperatures?city_id={id}`    | List temperature records for one city (404 if city not found) |

Example response of `POST /temperatures/update`:

```json
{"updated": 2, "failed": ["Qwertyville"]}
```

## Project structure

```
src/
├── main.py            # app, lifespan, router registration
├── config.py          # settings from .env (pydantic-settings)
├── database.py        # async engine, session factory, Base
├── dependencies.py    # get_db dependency, DBSession alias
├── city/
│   ├── models.py
│   ├── schemas.py
│   ├── crud.py
│   └── router.py
└── temperature/
    ├── models.py
    ├── schemas.py
    ├── crud.py
    ├── router.py
    └── weather.py     # WeatherAPI client
alembic/               # migrations
```

## Design choices

- **Modular structure.** Each domain (`city`, `temperature`) has its own models,
  schemas, CRUD functions and `APIRouter`; `main.py` only wires routers together.
- **Fully async stack.** `AsyncSession` with aiosqlite for the database and
  `httpx.AsyncClient` for the weather API, so the server is never blocked by I/O.
- **Dependency injection.** The database session is provided via `Depends(get_db)`
  (`DBSession` type alias), opened per request and closed automatically.
- **Parallel temperature fetching.** `POST /temperatures/update` requests all
  cities concurrently with `asyncio.gather` using one shared `httpx.AsyncClient`
  (connection reuse, 10 s timeout).
- **Graceful error handling for the external API.** If the temperature for a city
  cannot be fetched (unknown city, network error, invalid key), that city is
  skipped and returned in `failed`; the other cities are still saved.
- **Batch insert.** All new temperature records are saved with a single commit.
- **PUT is a full replacement.** All fields of a city are overwritten; omitted
  optional fields become `null`.
- **Unique city names.** Checked before create/update to return 400 instead of a
  database error.
- **Cascade delete.** Deleting a city also deletes its temperature records
  (ORM `cascade="all, delete-orphan"`).
- **Configuration via environment.** The API key and database URL live in `.env`
  (not committed); `.env.example` shows the required variables.

## Assumptions and simplifications

- SQLite is used as the database; it can be switched via `DATABASE_URL`.
- Temperatures are stored in °C (`temp_c` from WeatherAPI).
- `date_time` is the server's local time at the moment of the update; all records
  of one update share the same timestamp.
- City names are sent to WeatherAPI as-is, so a city must have a name that
  WeatherAPI recognizes.
- Tables are also created on startup (`create_all` in lifespan) for convenience;
  Alembic is the primary way to manage the schema.

---



## Task Description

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
