from uuid import uuid4

from flask import g, request
from sqlalchemy.orm import Session

from repositories import CustomerRepository
from services import CustomerService
from services.auth import authenticate, authorize


def add_middleware(app, engine):
    @app.before_request
    def start_request():
        g.request_id = uuid4().hex
        if request.endpoint is None or request.method == "OPTIONS":
            return
        if request.blueprint in {"openapi", "swagger"} or request.endpoint == "token":
            return
        g.identity = authenticate()
        authorize(g.identity, request.method)
        g.session = Session(engine)
        g.service = CustomerService(CustomerRepository(g.session))

    @app.after_request
    def finish_request(response):
        response.headers["X-Request-ID"] = g.request_id
        if "identity" in g:
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.teardown_request
    def close_session(error):
        if "session" in g:
            g.session.close()
