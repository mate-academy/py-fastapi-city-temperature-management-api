# Weather & Cities API

FastAPI приложение для управления данными о городах и сбора истории температур.

## 🚀 Технологии
- **FastAPI**: Современный веб-фреймворк.
- **SQLAlchemy 2.0 (Async)**: ORM для работы с БД.
- **SQLite + aiosqlite**: Асинхронная локальная база данных.
- **Pydantic v2**: Валидация данных.
- **httpx**: Асинхронный HTTP-клиент для получения погоды.

## 📦 Установка и запуск

1. Клонируйте репозиторий и перейдите в папку проекта.
2. Создайте виртуальное окружение и активируйте его:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Для Windows: venv\Scripts\activate
   ```
3. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```
4. Запустите приложение:
   ```bash
   uvicorn app.main:app --reload
   ```
5. Документация Swagger будет доступно по адресу http://127.0.0.1:8000/docs.
