import runpy
import shutil
from pathlib import Path

import jwt
import pytest
from dotenv import dotenv_values

from app import create_app
from tests.settings import CONFIG


def test_setup_preserves_secrets(tmp_path):
    script = tmp_path / "setup_lab.py"
    shutil.copyfile(Path(__file__).resolve().parents[1] / script.name, script)
    runpy.run_path(str(script), run_name="__main__")
    env = tmp_path / ".env"
    credentials = dotenv_values(env)
    app = create_app("sqlite://", credentials)
    assert app.test_client().get("/customers").status_code == 401
    with pytest.raises(SystemExit, match="left unchanged"):
        runpy.run_path(str(script), run_name="__main__")
    assert dotenv_values(env) == credentials


def test_duplicate_keys_rejected():
    with pytest.raises(RuntimeError, match="distinct"):
        create_app("sqlite://", {**CONFIG, "ADMIN_API_KEY": CONFIG["READER_API_KEY"]})


def test_unknown_role():
    client = create_app("sqlite://", CONFIG).test_client()
    response = client.post("/auth/token", headers={"X-API-Key": CONFIG["READER_API_KEY"]})
    key = CONFIG["JWT_SECRET"]
    claims = jwt.decode(
        response.json["access_token"], key, algorithms=["HS256"], audience="customer-api"
    )
    token = jwt.encode({**claims, "role": "unknown"}, key, algorithm="HS256")
    assert client.get("/customers", headers={"Authorization": f"Bearer {token}"}).status_code == 401


def test_missing_route_and_preflight():
    client = create_app("sqlite://", CONFIG).test_client()
    assert client.get("/unknown").status_code == 404
    assert client.options("/customers").status_code == 200


def test_unexpected_error_hides_details():
    app = create_app("sqlite://", CONFIG)

    def fail():
        raise RuntimeError("sensitive value")

    app.view_functions["token"] = fail
    response = app.test_client().post("/auth/token")
    assert response.status_code == 500
    assert response.json == {"message": "Internal server error"}
    assert response.headers["X-Request-ID"]
