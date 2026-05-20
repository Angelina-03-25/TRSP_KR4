import pytest
from httpx import ASGITransport, AsyncClient
from app.main import app
from app.routers.users import user_db
from faker import Faker

fake = Faker()

@pytest.fixture(autouse=True)
def clear_user_db():
    user_db.clear()
    yield

@pytest.fixture
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac

@pytest.mark.asyncio
async def test_register_user_success(client):
    user_data = {
        "username": fake.user_name(),
        "age": fake.random_int(min=19, max=80),
        "email": fake.email(),
        "password": fake.password(length=10),
        "phone": fake.phone_number()
    }
    response = await client.post("/users/register", json=user_data)
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == user_data["username"]
    assert data["email"] == user_data["email"]

@pytest.mark.asyncio
async def test_register_user_invalid_age(client):
    user_data = {
        "username": fake.user_name(),
        "age": 17,
        "email": fake.email(),
        "password": fake.password(length=10)
    }
    response = await client.post("/users/register", json=user_data)
    assert response.status_code == 422

@pytest.mark.asyncio
async def test_register_user_admin_username(client):
    user_data = {
        "username": "admin_user",
        "age": 25,
        "email": fake.email(),
        "password": fake.password(length=10)
    }
    response = await client.post("/users/register", json=user_data)
    assert response.status_code == 400
    assert "admin" in response.json()["detail"]

@pytest.mark.asyncio
async def test_get_user_success(client):
    user_data = {
        "username": fake.user_name(),
        "age": 25,
        "email": fake.email(),
        "password": "password123",
        "phone": "123456789"
    }
    register_response = await client.post("/users/register", json=user_data)
    user_id = register_response.json()["id"]
    
    response = await client.get(f"/users/{user_id}")
    assert response.status_code == 200
    assert response.json()["username"] == user_data["username"]

@pytest.mark.asyncio
async def test_get_user_not_found(client):
    response = await client.get("/users/99999")
    assert response.status_code == 404

@pytest.mark.asyncio
async def test_delete_user_success(client):
    user_data = {
        "username": fake.user_name(),
        "age": 25,
        "email": fake.email(),
        "password": "password123"
    }
    register_response = await client.post("/users/register", json=user_data)
    user_id = register_response.json()["id"]
    
    response = await client.delete(f"/users/{user_id}")
    assert response.status_code == 204
    
    get_response = await client.get(f"/users/{user_id}")
    assert get_response.status_code == 404

@pytest.mark.asyncio
async def test_delete_user_not_found(client):
    response = await client.delete("/users/99999")
    assert response.status_code == 404