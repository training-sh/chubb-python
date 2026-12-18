"""Run with python3 -m uvicorn openapi_demo:app --reload."""
from fastapi import FastAPI
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.openapi.utils import get_openapi

from swagger_api import Customer, Signup, ErrorMessage
from swagger_api import list_customers, get_customer, register_customer


def build_app() -> FastAPI:
    app = FastAPI(
        title="Customer Directory",
        version="1.0.0",
        openapi_url="/api/schema.json",
        docs_url=None,
        redoc_url=None,
    )

    app.get("/customers", response_model=list[Customer], tags=["Customers"],
            operation_id="listCustomers")(list_customers)
    app.get("/customers/{customer_id}", response_model=Customer, tags=["Customers"],
            operation_id="findCustomer",
            responses={404: {"model": ErrorMessage, "description": "Unknown ID"}})(get_customer)
    app.post("/customers", response_model=Customer, status_code=201,
             operation_id="registerCustomer", tags=["Customers"])(register_customer)

    @app.get("/health", include_in_schema=False)
    def health():
        return {"status": "ok"}

    @app.get("/swagger", include_in_schema=False)
    def swagger():
        return get_swagger_ui_html(
            openapi_url=app.openapi_url,
            title="Explore the Customer Directory",
        )

    def custom_openapi():
        if app.openapi_schema is None:
            schema = get_openapi(
                title=app.title,
                version=app.version,
                openapi_version=app.openapi_version,
                routes=app.routes,
            )
            schema["info"]["description"] = "Search and register customers."
            schema["info"]["x-owner"] = "Customer team"
            app.openapi_schema = schema
        return app.openapi_schema

    app.openapi = custom_openapi
    return app


app = build_app()
