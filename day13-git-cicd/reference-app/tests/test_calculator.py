from app import app
from calculator import add


def test_positive():
    assert add(10, 5) == 15


def test_negative():
    assert add(-4, -3) == -7


def test_zero():
    assert add(8, 0) == 8


def test_add_route():
    response = app.test_client().get("/add?a=10&b=5")
    assert response.status_code == 200
    assert response.get_json() == {"result": 15}


def test_subtract():
    from calculator import subtract
    assert subtract(10, 5) == 5


def test_subtract_route():
    response = app.test_client().get("/subtract?a=10&b=5")
    assert response.status_code == 200
    assert response.get_json() == {"result": 5}


def test_divide():
    response = app.test_client().get("/divide?a=10&b=2")
    assert response.status_code == 200
    assert response.get_json() == {"result": 5.0}


def test_zero_divisor():
    response = app.test_client().get("/divide?a=10&b=0")
    assert response.status_code == 400
    assert response.get_json() == {"error": "Division by zero is not allowed"}
