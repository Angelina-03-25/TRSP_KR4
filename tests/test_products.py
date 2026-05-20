import pytest
from httpx import ASGITransport, AsyncClient
from app.main import app
from app.database import Base, engine, get_db
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from faker import Faker

fake = Faker()

TEST_DATABASE_URL = "sqlite:///./test.db"
test_engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(autouse=True)
def setup_database():
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)

@pytest.fixture
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac

@pytest.mark.asyncio
async def test_create_product_success(client):
    product_data = {
        "title": fake.word(),
        "price": fake.random_int(min=1, max=1000),
        "count": fake.random_int(min=1, max=100)
    }
    response = await client.post("/products/", json=product_data)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == product_data["title"]
    assert data["price"] == product_data["price"]
    assert data["count"] == product_data["count"]
    assert "id" in data

@pytest.mark.asyncio
async def test_create_product_invalid_price(client):
    product_data = {
        "title": fake.word(),
        "price": -10,
        "count": 5
    }
    response = await client.post("/products/", json=product_data)
    assert response.status_code == 400
    assert "CustomExceptionA" in response.json().get("type", "")

@pytest.mark.asyncio
async def test_get_product_success(client):

    product_data = {
        "title": fake.word(),
        "price": fake.random_int(min=1, max=1000),
        "count": fake.random_int(min=1, max=100)
    }
    create_response = await client.post("/products/", json=product_data)
    product_id = create_response.json()["id"]
    
    response = await client.get(f"/products/{product_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == product_data["title"]

@pytest.mark.asyncio
async def test_get_product_not_found(client):
    response = await client.get("/products/99999")
    assert response.status_code == 404
    assert "CustomExceptionB" in response.json().get("type", "")

@pytest.mark.asyncio
async def test_update_description_success(client):
    product_data = {
        "title": fake.word(),
        "price": fake.random_int(min=1, max=1000),
        "count": fake.random_int(min=1, max=100)
    }
    create_response = await client.post("/products/", json=product_data)
    product_id = create_response.json()["id"]
    
    update_data = {"description": fake.sentence()}
    response = await client.put(f"/products/{product_id}/description", json=update_data)
    assert response.status_code == 200
    assert response.json()["description"] == update_data["description"]

@pytest.mark.asyncio
async def test_delete_product_success(client):
    product_data = {
        "title": fake.word(),
        "price": fake.random_int(min=1, max=1000),
        "count": fake.random_int(min=1, max=100)
    }
    create_response = await client.post("/products/", json=product_data)
    product_id = create_response.json()["id"]
    
    response = await client.delete(f"/products/{product_id}")
    assert response.status_code == 204