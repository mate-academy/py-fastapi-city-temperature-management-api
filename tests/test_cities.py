import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.database import Base, get_db
from app.main import app
from app.services.weather import WeatherReading, WeatherService


@pytest_asyncio.fixture
async def client():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    async def override_get_db():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as test_client:
        yield test_client
    app.dependency_overrides.clear()
    await engine.dispose()


@pytest.mark.asyncio
async def test_city_crud(client):
    create_response = await client.post(
        "/cities",
        json={"name": "Kyiv", "additional_info": "Capital of Ukraine"},
    )
    assert create_response.status_code == 201
    city = create_response.json()
    assert city["name"] == "Kyiv"

    list_response = await client.get("/cities")
    assert list_response.status_code == 200
    assert len(list_response.json()) == 1

    update_response = await client.put(
        f"/cities/{city['id']}",
        json={"additional_info": "Updated information"},
    )
    assert update_response.status_code == 200
    assert update_response.json()["additional_info"] == "Updated information"

    delete_response = await client.delete(f"/cities/{city['id']}")
    assert delete_response.status_code == 204
    assert (await client.get("/cities")).json() == []


@pytest.mark.asyncio
async def test_temperature_update_and_filter(client, monkeypatch):
    city_response = await client.post("/cities", json={"name": "Lviv"})
    city = city_response.json()

    async def fake_fetch_temperature(self, city_id, city_name):
        assert city_name == "Lviv"
        return WeatherReading(city_id=city_id, temperature=12.5)

    monkeypatch.setattr(WeatherService, "fetch_temperature", fake_fetch_temperature)

    update_response = await client.post("/temperatures/update")
    assert update_response.status_code == 200
    records = update_response.json()
    assert len(records) == 1
    assert records[0]["city_id"] == city["id"]
    assert records[0]["temperature"] == 12.5

    all_records = await client.get("/temperatures")
    assert all_records.status_code == 200
    assert len(all_records.json()) == 1

    filtered = await client.get(f"/temperatures?city_id={city['id']}")
    assert filtered.status_code == 200
    assert len(filtered.json()) == 1


@pytest.mark.asyncio
async def test_temperature_update_handles_unexpected_fetch_error(client, monkeypatch):
    await client.post("/cities", json={"name": "Odesa"})

    async def failing_fetch_temperature(self, city_id, city_name):
        raise RuntimeError("unexpected provider failure")

    monkeypatch.setattr(WeatherService, "fetch_temperature", failing_fetch_temperature)

    response = await client.post("/temperatures/update")

    assert response.status_code == 502
    detail = response.json()["detail"]
    assert "unexpected provider failure" in detail["errors"][0]
