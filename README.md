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

## Implementation

The application is organized into FastAPI routers, Pydantic schemas, SQLAlchemy models,
async CRUD modules, and external weather-service integration:

```text
app/
  main.py
  database.py
  models.py
  schemas.py
  crud/
  routers/
  services/
tests/
```

City and temperature data are stored in SQLite using an async SQLAlchemy session
(`aiosqlite`). Dependency injection provides one database session per request.
Temperature updates use `httpx.AsyncClient` and the Open-Meteo geocoding and forecast
APIs, so no third-party API key is required.

### Assumptions

- City names are resolved through Open-Meteo geocoding and the first matching location
  is used.
- A successful partial weather update stores available readings and ignores individual
  city failures; an update fails with HTTP 502 only when no readings can be fetched.
- Times are stored in UTC.

## Setup

Create and activate the virtual environment:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run

Start the development server from the project root:

```powershell
uvicorn app.main:app --reload
```

Open the interactive documentation at `http://127.0.0.1:8000/docs`.
The SQLite database is created automatically as `city_temperature.db`.

## API Summary

| Method | Endpoint | Purpose |
| --- | --- | --- |
| POST | `/cities` | Create a city |
| GET | `/cities` | List cities |
| GET | `/cities/{city_id}` | Retrieve a city |
| PUT | `/cities/{city_id}` | Update a city |
| DELETE | `/cities/{city_id}` | Delete a city |
| POST | `/temperatures/update` | Fetch and store current temperatures |
| GET | `/temperatures` | List all temperature history |
| GET | `/temperatures?city_id={city_id}` | List temperature history for a city |

## Tests

```powershell
pytest
```
