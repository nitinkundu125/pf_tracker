from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from app.main import app
from app.db.session import get_session
import pytest
import io
import uuid

# Use in-memory SQLite for testing
sqlite_file_name = "test_portfolio.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

engine = create_engine(sqlite_url, connect_args={"check_same_thread": False})

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def get_session_override():
    with Session(engine) as session:
        yield session

app.dependency_overrides[get_session] = get_session_override

@pytest.fixture(name="client")
def client_fixture():
    create_db_and_tables()
    yield TestClient(app)
    SQLModel.metadata.drop_all(engine)

def test_create_portfolio(client):
    response = client.post("/api/v1/portfolio/")
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert "created_at" in data

def test_import_zerodha_error_validation(client):
    # Create portfolio
    p_res = client.post("/api/v1/portfolio/")
    pid = p_res.json()["id"]

    # Invalid CSV (Missing header)
    csv_content = "sym,qty\nINFY,10"
    files = {"file": ("tradebook.csv", io.BytesIO(csv_content.encode()), "text/csv")}
    
    response = client.post(
        "/api/v1/import/upload",
        data={"portfolio_id": pid},
        files=files
    )
    # Should fail due to header detection returning False -> Unsupported Broker
    assert response.status_code == 400
    assert "Unsupported broker" in response.json()["detail"]

def test_import_valid_zerodha(client):
    p_res = client.post("/api/v1/portfolio/")
    pid = p_res.json()["id"]

    # Mock Zerodha Format
    csv_content = """symbol,exchange,trade_date,type,quantity,price,segment
TCS,NSE,2023-01-01,BUY,10,3200,EQ
INFY,NSE,2023-01-02,BUY,5,1500,EQ
"""
    files = {"file": ("tradebook.csv", io.BytesIO(csv_content.encode()), "text/csv")}
    
    response = client.post(
        "/api/v1/import/upload",
        data={"portfolio_id": pid},
        files=files
    )
    assert response.status_code == 200
    assert response.json()["count"] == 2

def test_negative_quantity_fail(client):
    p_res = client.post("/api/v1/portfolio/")
    pid = p_res.json()["id"]

    csv_content = """symbol,exchange,trade_date,type,quantity,price,segment
TCS,NSE,2023-01-01,BUY,-10,3200,EQ
"""
    files = {"file": ("tradebook.csv", io.BytesIO(csv_content.encode()), "text/csv")}
    
    response = client.post(
        "/api/v1/import/upload",
        data={"portfolio_id": pid},
        files=files
    )
    # 400 Bad Request due to validation
    assert response.status_code == 400
    assert "Negative quantity" in response.json()["detail"]

def test_analytics(client):
    p_res = client.post("/api/v1/portfolio/")
    pid = p_res.json()["id"]

    # Import some trades
    csv_content = """symbol,exchange,trade_date,type,quantity,price,segment
TCS,NSE,2023-01-01,BUY,10,1000,EQ
"""
    files = {"file": ("tradebook.csv", io.BytesIO(csv_content.encode()), "text/csv")}
    client.post("/api/v1/import/upload", data={"portfolio_id": pid}, files=files)
    
    # Check analytics
    # Note: Market Data will fail or return default/cache. Analysis Service handles this.
    response = client.get(f"/api/v1/analytics/{pid}/summary")
    assert response.status_code == 200
    data = response.json()
    assert data["total_invested"] == 10000
    assert "current_value" in data
