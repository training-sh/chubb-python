import secrets
from datetime import UTC, datetime, timedelta

import jwt
from flask import current_app, request
from werkzeug.datastructures import WWWAuthenticate
from werkzeug.exceptions import Forbidden, Unauthorized

from schemas import Identity, TokenResponse

ISSUER = "customer-lab"
AUDIENCE = "customer-api"
LIFETIME = 900
SCHEMES = {
    "ApiKey": {"type": "apiKey", "in": "header", "name": "X-API-Key"},
    "Bearer": {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"},
}


def validate_secrets(config):
    values = [config.get(key) for key in ("READER_API_KEY", "ADMIN_API_KEY", "JWT_SECRET")]
    if (
        not all(isinstance(v, str) and len(v) >= 32 and v.isascii() and v.isalnum() for v in values)
        or len(set(values)) != 3
    ):
        raise RuntimeError("Set three distinct secrets using python3 setup_lab.py")


def issue_token():
    key = request.headers.get("X-API-Key", "").encode()
    for role in ("reader", "admin"):
        if secrets.compare_digest(key, current_app.config[f"{role.upper()}_API_KEY"].encode()):
            break
    else:
        raise Unauthorized("Missing or invalid API key", www_authenticate=WWWAuthenticate("ApiKey"))

    now = datetime.now(UTC)
    claims = {
        "sub": f"{role}-client",
        "role": role,
        "iss": ISSUER,
        "aud": AUDIENCE,
        "iat": now,
        "exp": now + timedelta(seconds=LIFETIME),
    }
    token = jwt.encode(claims, current_app.config["JWT_SECRET"], algorithm="HS256")
    return TokenResponse(access_token=token, expires_in=LIFETIME).model_dump()


def authenticate():
    scheme, _, token = request.headers.get("Authorization", "").partition(" ")
    try:
        if scheme.lower() != "bearer" or not token:
            raise jwt.InvalidTokenError()
        claims = jwt.decode(
            token,
            current_app.config["JWT_SECRET"],
            algorithms=["HS256"],
            issuer=ISSUER,
            audience=AUDIENCE,
            options={"require": ["sub", "role", "iss", "aud", "iat", "exp"]},
        )
        if claims["role"] not in ("reader", "admin"):
            raise jwt.InvalidTokenError()
    except jwt.InvalidTokenError as error:
        raise Unauthorized(
            "Missing, invalid or expired token", www_authenticate=WWWAuthenticate("Bearer")
        ) from error
    return Identity(subject=claims["sub"], role=claims["role"])


def authorize(identity, method):
    if method not in {"GET", "HEAD"} and identity.role != "admin":
        raise Forbidden("Admin role required")
