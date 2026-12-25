
import pytest

from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True

    with app.test_client() as test_client:
        yield test_client


def test_home_page(client):
    response = client.get("/")

    assert response.status_code == 200


def test_invalid_upload_method(client):
    response = client.get("/upload")

    assert response.status_code in [200, 405]


def test_ask_without_data(client):
    response = client.post("/ask", json={})

    assert response.status_code == 400

    data = response.get_json()

    assert data["success"] is False


def test_ask_without_question(client):
    response = client.post(
        "/ask",
        json={
            "filename": "NexaTech_Solutions_Annual_Report_2024_25.pdf",
            "question": ""
        }
    )

    assert response.status_code == 400


def test_unknown_route(client):
    response = client.get("/this-page-does-not-exist")

    assert response.status_code == 404
