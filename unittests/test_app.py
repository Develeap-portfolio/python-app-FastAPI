from fastapi.testclient import TestClient
from unittest.mock import patch
from src.main import app

client = TestClient(app)

def test_whoami():
    response = client.get("/whoami")
    assert response.status_code == 200
    assert "version" in response.json()

@patch("src.main.r.ping", return_value=True)
def test_health_ok(mock_ping):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

@patch("src.main.check_redis", return_value=False)
def test_health_fail(mock_check):
    response = client.get("/health")
    assert response.status_code == 503
    assert response.json()["detail"] == "Redis not available"

@patch("src.main.r.ping", return_value=True)
@patch("src.main.r.keys", return_value=["person:1"])
@patch("src.main.r.get", return_value='{"name": "Alice", "age": 30, "email": "alice@example.com"}')
def test_get_all_people(mock_get, mock_keys, mock_ping):
    response = client.get("/person")
    assert response.status_code == 200
    people = response.json()
    assert isinstance(people, list)
    assert people[0]["name"] == "Alice"
    assert people[0]["id"] == "1"

@patch("src.main.r.ping", return_value=True)
@patch("src.main.r.exists", return_value=False)
@patch("src.main.r.set", return_value=True)
def test_add_person(mock_set, mock_exists, mock_ping):
    person = {"name": "Bob", "age": 25, "email": "bob@example.com"}
    response = client.post("/person/123", json=person)
    assert response.status_code == 200
    assert response.json()["id"] == "123"

@patch("src.main.r.ping", return_value=True)
@patch("src.main.r.exists", return_value=True)
@patch("src.main.r.delete", return_value=1)
def test_delete_person_success(mock_delete, mock_exists, mock_ping):
    response = client.delete("/person/123")
    assert response.status_code == 200
    assert response.json()["id"] == "123"
    assert response.json()["message"] == "Person deleted successfully"
    mock_exists.assert_called_once_with("person:123")
    mock_delete.assert_called_once_with("person:123")

@patch("src.main.r.ping", return_value=True)
@patch("src.main.r.exists", return_value=False)
def test_delete_person_not_found(mock_exists, mock_ping):
    response = client.delete("/person/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Person not found"
    mock_exists.assert_called_once_with("person:999")

@patch("src.main.check_redis", return_value=False)
def test_delete_person_redis_unavailable(mock_check):
    response = client.delete("/person/123")
    assert response.status_code == 503
    assert response.json()["detail"] == "Redis not available"
