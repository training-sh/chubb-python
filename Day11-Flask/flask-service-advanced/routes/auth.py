from flask import g, make_response

from schemas import Error, Identity, TokenResponse
from services.auth import issue_token


def add_auth_routes(app):
    @app.post("/auth/token", security=[{"ApiKey": []}], responses={200: TokenResponse, 401: Error})
    def token():
        """Exchange X-API-Key for a signed access token"""
        response = make_response(issue_token())
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.get("/auth/me", security=[{"Bearer": []}], responses={200: Identity, 401: Error})
    def me():
        """Inspect the authenticated client and role"""
        return g.identity.model_dump()
