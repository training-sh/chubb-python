import pytest

from app import create_app

DATA = {
    "name": "Demo Student",
    "age": 18,
    "pan": {"number": "TESTP1234Z"},
    "aadhaar": {"number": "234567890123"},
}


@pytest.fixture
def client():
    app = create_app("sqlite://")
    app.testing = True
    return app.test_client()


def test_crud(client):
    response = client.post("/customers", json=DATA)
    assert response.status_code == 201
    assert response.json == {"id": 1, "name": "Demo Student", "age": 18}
    url = "/customers/1"
    assert client.get(url).json == response.json
    assert client.get("/customers?min_age=19").json == []
    assert client.put(url, json={**DATA, "age": 25}).status_code == 200
    assert client.get("/customers?min_age=19").json[0]["age"] == 25
    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404


@pytest.mark.parametrize(
    "change",
    [
        {"age": 17},
        {"age": "18"},
        {"name": " "},
        {"pan": {"number": "bad"}},
        {"aadhaar": {"number": "123"}},
        {"unexpected": True},
    ],
)
def test_validation(client, change):
    result = client.post("/customers", json={**DATA, **change})
    assert result.status_code == 422
    assert "234567890123" not in result.text
    assert client.get("/customers").json == []


@pytest.mark.parametrize(
    "change",
    [
        {"pan": {"number": "TESTP4321Z"}},
        {"aadhaar": {"number": "345678901234"}},
    ],
)
def test_duplicate(client, change):
    client.post("/customers", json=DATA)
    assert client.post("/customers", json={**DATA, **change}).status_code == 409
    assert len(client.get("/customers").json) == 1


def test_docs(client):
    assert client.get("/openapi/swagger").status_code == 200
    paths = client.get("/openapi/openapi.json").json["paths"]
    assert "201" in paths["/customers"]["post"]["responses"]
    assert "delete" in paths["/customers/{customer_id}"]
    assert client.get("/customers?min_age=young").status_code == 422


def test_probes(client):
    assert client.get("/livez").status_code == 200
    assert client.get("/readyz").status_code == 200
