# City & Temperature Management API

A RESTful API built with **FastAPI** for managing city information and tracking temperature data. 
The application allows users to perform CRUD operations on cities, retrieve current weather information from an external API, and store historical temperature records in a SQLite database.

## Features

### 1. City Management API

Provides CRUD operations for managing cities:

- Create a new city.
- Retrieve a list of all cities.
- Retrieve details of a specific city.
- Update existing city information.
- Delete a city.

Each city contains:
- `id` – unique identifier.
- `name` – city name.
- `additional_info` – optional additional information.

### 2. Temperature Management API

Provides functionality for collecting and retrieving temperature data:

- Fetch current temperature data for all cities stored in the database.
- Store retrieved temperature records in the database.
- Retrieve all historical temperature records.
- Filter temperature records by city ID.

Each temperature record contains:
- `id` – unique identifier.
- `city_id` – reference to the associated city.
- `date_time` – date and time when the temperature was recorded.
- `temperature` – recorded temperature value.

## Technologies Used

- **Python** – programming language.
- **FastAPI** – web framework for building REST APIs.
- **SQLAlchemy** – ORM for database operations.
- **SQLite** – relational database.
- **Pydantic** – data validation and serialization.
- **Alembic** – database schema migrations.
- **HTTPX** – asynchronous HTTP requests to external weather services.
- **Uvicorn** – ASGI server.


## Installation and Setup

### 1. Clone the repository

```bash
git clone <repository-url>
cd <project-directory>
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate the environment:

**Windows:**
```bash
.venv\Scripts\activate
```

**Linux / macOS:**
```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root if your application uses environment variables.

For example:

```env
DATABASE_URL=sqlite+aiosqlite:///./<name_of_database.db>
```

Add any required external weather API configuration if applicable.

### 5. Apply database migrations

If Alembic is configured:

```bash
alembic upgrade head
```

### 6. Run the application

```bash
uvicorn app.main:app --reload
```

The application will be available at:

http://127.0.0.1:8000

## API Documentation

FastAPI automatically generates interactive API documentation.

- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc



### Separation of Concerns

The application is organized into separate modules:

- **Models** – define SQLAlchemy database models.
- **Schemas** – define Pydantic models for request validation and response serialization.
- **Routers** – handle HTTP endpoints and request processing.
- **Services** – contain business logic, including external weather API communication in weather_service.py.
- **Database** – manages database configuration and sessions.
- **Dependencies** – provide reusable dependencies through FastAPI dependency injection in get_database.py.


### Data Relationships

Each temperature record is associated with a city through `city_id`, creating a relationship between the City and Temperature tables.

This allows the application to maintain historical temperature data for each city.

## Assumptions and Simplifications

- SQLite is used instead of a more complex database system.
- Each temperature update creates a new historical record rather than overwriting existing data.
- Temperature data is retrieved from an external weather service.
- The external weather service must support the cities being tracked.
- The application assumes that cities have valid names and can be resolved by the selected weather service.
- Authentication and authorization are outside the scope of this task.
- The application is designed as a backend REST API without a frontend interface.


## License

This project was created as part of a technical assessment.
