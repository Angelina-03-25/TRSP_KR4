import pytest
from httpx import ASGITransport, AsyncClient
from app.main import app
from faker import Faker

fake = Faker()

@pytest.fixture
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac

@pytest.mark.asyncio
async def test_validation_invalid_email(client):
    user_data = {
        "username": fake.user_name(),
        "age": 25,
        "email": "not-an-email",
        "password": "password123"
    }
    response = await client.post("/users/register", json=user_data)
    assert response.status_code == 422
    assert "ValidationError" in response.json().get("type", "")

@pytest.mark.asyncio
async def test_validation_password_too_short(client):
    user_data = {
        "username": fake.user_name(),
        "age": 25,
        "email": fake.email(),
        "password": "short"
    }
    response = await client.post("/users/register", json=user_data)
    assert response.status_code == 422

@pytest.mark.asyncio
async def test_validation_age_too_low(client):
    user_data = {
        "username": fake.user_name(),
        "age": 15,
        "email": fake.email(),
        "password": "password123"
    }
    response = await client.post("/users/register", json=user_data)
    assert response.status_code == 422

@pytest.mark.asyncio
async def test_validation_age_too_high(client):
    user_data = {
        "username": fake.user_name(),
        "age": 200,
        "email": fake.email(),
        "password": "password123"
    }
    response = await client.post("/users/register", json=user_data)
    assert response.status_code == 422