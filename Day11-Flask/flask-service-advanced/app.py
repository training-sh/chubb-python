import os

from flask_openapi3 import Info, OpenAPI
from sqlalchemy import create_engine

from config import DATABASE_URL
from errors import add_error_handlers, invalid_input
from middleware import add_middleware
from models import Base
from routes import add_auth_routes, add_customer_routes
from schemas import Error
from services.auth import SCHEMES, validate_secrets


def create_app(database_url=DATABASE_URL, config=None):
    app = OpenAPI(
        __name__,
        info=Info(title="Advanced Customer Lab", version="2.0"),
        security_schemes=SCHEMES,
        validation_error_callback=invalid_input,
        validation_error_model=Error,
    )
    for key in ("JWT_SECRET", "ADMIN_API_KEY", "READER_API_KEY"):
        app.config[key] = os.getenv(key)
    app.config.update(config or {})
    validate_secrets(app.config)
    engine = create_engine(database_url, pool_pre_ping=True, hide_parameters=True)
    Base.metadata.create_all(engine)
    add_error_handlers(app)
    add_middleware(app, engine)
    add_auth_routes(app)
    add_customer_routes(app)
    return app
