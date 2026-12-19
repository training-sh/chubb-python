from flask import g, make_response
from flask_openapi3 import Info, OpenAPI
from sqlalchemy import create_engine, text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from config import configured_url
from models import Base
from repositories import CustomerRepository
from schemas import CustomerList, CustomerPath, Error, Filters, PublicCustomer, Registration
from services import CustomerService


def invalid_input(error):
    fields = [".".join(map(str, item["loc"])) for item in error.errors()]
    return make_response({"message": "Invalid fields: " + ", ".join(fields)}, 422)


def create_app(database_url=None):
    app = OpenAPI(
        __name__,
        info=Info(title="Customer Lab", version="1.0"),
        validation_error_callback=invalid_input,
        validation_error_model=Error,
    )
    app.config["MAX_CONTENT_LENGTH"] = 16384
    engine = create_engine(
        database_url or configured_url(), pool_pre_ping=True, hide_parameters=True
    )
    if engine.dialect.name == "sqlite":
        Base.metadata.create_all(engine)

    @app.route("/livez")
    def live():
        return {"status": "alive"}

    @app.route("/readyz")
    def ready():
        try:
            g.session.execute(text("SELECT id FROM customers LIMIT 1"))
        except SQLAlchemyError:
            return {"status": "unavailable"}, 503
        return {"status": "ready"}

    @app.before_request
    def start_request():
        g.session = Session(engine)
        g.service = CustomerService(CustomerRepository(g.session))

    @app.teardown_request
    def close_session(error):
        if "session" in g:
            g.session.close()

    @app.errorhandler(404)
    def missing(error):
        return {"message": error.description}, 404

    @app.errorhandler(IntegrityError)
    def duplicate(error):
        g.session.rollback()
        return {"message": "PAN or Aadhaar already registered"}, 409

    @app.post("/customers", responses={201: PublicCustomer, 409: Error})
    def create_customer(body: Registration):
        """Register a customer"""
        return g.service.register(body), 201

    @app.get("/customers", responses={200: CustomerList})
    def list_customers(query: Filters):
        """List customers by minimum age"""
        return g.service.list(query.min_age)

    @app.get("/customers/<int:customer_id>", responses={200: PublicCustomer, 404: Error})
    def get_customer(path: CustomerPath):
        """Find one customer"""
        return g.service.public(g.service.find(path.customer_id))

    @app.put(
        "/customers/<int:customer_id>", responses={200: PublicCustomer, 404: Error, 409: Error}
    )
    def replace_customer(path: CustomerPath, body: Registration):
        """Replace all registration fields"""
        return g.service.register(body, path.customer_id)

    @app.delete(
        "/customers/<int:customer_id>", responses={204: {"description": "Deleted"}, 404: Error}
    )
    def delete_customer(path: CustomerPath):
        """Delete a customer"""
        g.service.delete(path.customer_id)
        return "", 204

    return app
