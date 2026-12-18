from flask import g

from schemas import CustomerPage, CustomerPath, Error, Filters, PublicCustomer, Registration

READ = {401: Error}
WRITE = {401: Error, 403: Error}
SECURITY = [{"Bearer": []}]


def add_customer_routes(app):
    @app.post("/customers", security=SECURITY, responses={201: PublicCustomer, 409: Error, **WRITE})
    def create_customer(body: Registration):
        """Register a customer (admin)"""
        return g.service.register(body), 201

    @app.get("/customers", security=SECURITY, responses={200: CustomerPage, **READ})
    def list_customers(query: Filters):
        """Filter by name and age, then return a page ordered by ID"""
        return g.service.list(query)

    @app.get(
        "/customers/<int:customer_id>",
        security=SECURITY,
        responses={200: PublicCustomer, 404: Error, **READ},
    )
    def get_customer(path: CustomerPath):
        """Find one customer"""
        return g.service.public(g.service.find(path.customer_id))

    @app.put(
        "/customers/<int:customer_id>",
        security=SECURITY,
        responses={200: PublicCustomer, 404: Error, 409: Error, **WRITE},
    )
    def replace_customer(path: CustomerPath, body: Registration):
        """Replace all registration fields (admin)"""
        return g.service.register(body, path.customer_id)

    @app.delete(
        "/customers/<int:customer_id>",
        security=SECURITY,
        responses={204: {"description": "Deleted"}, 404: Error, **WRITE},
    )
    def delete_customer(path: CustomerPath):
        """Delete a customer (admin)"""
        g.service.delete(path.customer_id)
        return "", 204
