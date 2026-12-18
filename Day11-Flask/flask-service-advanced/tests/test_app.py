import pytest

from app import create_app
from tests.settings import CONFIG

DATA = {
    "name": "Demo Student",
    "age": 18,
    "pan": {"number": "TESTP1234Z"},
    "aadhaar": {"number": "234567890123"},
}


@pytest.fixture
def guest():
    return create_app("sqlite://", CONFIG).test_client()


def login(client, role):
    response = client.post("/auth/token", headers={"X-API-Key": CONFIG[role.upper() + "_API_KEY"]})
    assert response.status_code == 200
    client.environ_base["HTTP_AUTHORIZATION"] = "Bearer " + response.json["access_token"]


@pytest.fixture
def client(guest):
    login(guest, "admin")
    return guest


def test_crud(client):
    response = client.post("/customers", json=DATA)
    assert response.status_code == 201
    assert response.json == {"id": 1, "name": "Demo Student", "age": 18}
    url = "/customers/1"
    assert client.get(url).json == response.json
    assert client.get("/customers?min_age=19").json["items"] == []
    assert client.put(url, json={**DATA, "age": 25}).status_code == 200
    assert client.get("/customers?min_age=19").json["items"][0]["age"] == 25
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
    assert client.get("/customers").json["items"] == []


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
    assert len(client.get("/customers").json["items"]) == 1


def test_docs(client):
    assert client.get("/openapi/swagger").status_code == 200
    paths = client.get("/openapi/openapi.json").json["paths"]
    assert "201" in paths["/customers"]["post"]["responses"]
    assert "delete" in paths["/customers/{customer_id}"]
    assert client.get("/customers?min_age=young").status_code == 422


def test_public_docs(guest):
    assert guest.get("/openapi/swagger").status_code == 200
    spec = guest.get("/openapi/openapi.json").json
    assert spec["paths"]["/auth/token"]["post"]["security"] == [{"ApiKey": []}]
    assert spec["paths"]["/customers"]["get"]["security"] == [{"Bearer": []}]


def test_authentication(guest):
    assert guest.post("/auth/token").status_code == 401
    assert guest.post("/auth/token", headers={"X-API-Key": "bad"}).status_code == 401
    response = guest.get("/customers")
    assert response.status_code == 401
    assert "WWW-Authenticate" in response.headers
    assert response.headers["X-Request-ID"] != guest.get("/customers").headers["X-Request-ID"]
    assert guest.get("/customers", headers={"Authorization": "Bearer invalid"}).status_code == 401


def test_authorization(guest):
    login(guest, "reader")
    assert guest.get("/auth/me").json["role"] == "reader"
    assert guest.get("/customers").status_code == 200
    assert guest.post("/customers", json=DATA).status_code == 403
    assert guest.put("/customers/1", json=DATA).status_code == 403
    assert guest.delete("/customers/1").status_code == 403


def test_tokens(client):
    import jwt

    token = client.environ_base["HTTP_AUTHORIZATION"].split()[1]
    secret = CONFIG["JWT_SECRET"]
    claims = jwt.decode(token, secret, algorithms=["HS256"], audience="customer-api")
    for patch, key in [({"exp": 1}, secret), ({"aud": "other"}, secret), ({}, "z" * 64)]:
        bad = jwt.encode({**claims, **patch}, key, algorithm="HS256")
        assert (
            client.get("/customers", headers={"Authorization": "Bearer " + bad}).status_code == 401
        )


def test_page(client):
    for i, name in enumerate(["Asha", "ASHA R", "Dev", "Asha S"]):
        body = {
            **DATA,
            "name": name,
            "age": 20 + i,
            "pan": {"number": f"TESTP123{i}Z"},
            "aadhaar": {"number": f"23456789012{i}"},
        }
        assert client.post("/customers", json=body).status_code == 201
    url = "/customers?min_age=20&max_age=22&name=asha&page_size=1"
    assert client.get(url + "&page=2").json == {
        "items": [{"id": 2, "name": "ASHA R", "age": 21}],
        "page": 2,
        "page_size": 1,
        "total": 2,
        "pages": 2,
    }
    assert client.get(url + "&page=3").json["items"] == []
    assert client.get("/customers?name=%25").json["total"] == 0


@pytest.mark.parametrize("query", ["page=0", "page_size=101", "min_age=50&max_age=22", "typo=1"])
def test_invalid_filters(client, query):
    assert client.get("/customers?" + query).status_code == 422
