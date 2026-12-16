# Weather & Cities API

A FastAPI application for managing city data and collecting temperature history.

## 🚀 Technologies
- **FastAPI**: A modern web framework.
- **SQLAlchemy 2.0 (Async)**: An ORM for database interactions.
- **SQLite + aiosqlite**: An asynchronous local database.
- **Pydantic v2**: Data validation.
- **httpx**: An asynchronous HTTP client for fetching weather data.

## 📦 Installation and Setup

1. Clone the repository and navigate to the project folder.
2. Create and activate a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # For Windows: venv\Scripts\activate
```
3. Install the dependencies:
```bash
pip install -r requirements.txt
```
4. Run the application:
```bash
uvicorn app.main:app --reload
```
5. The Swagger documentation will be available at http://127.0.0.1:8000/docs.