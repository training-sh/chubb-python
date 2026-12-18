from werkzeug.exceptions import NotFound

from models import Customer
from schemas import PublicCustomer


class CustomerService:
    def __init__(self, repository):
        self.repository = repository

    def find(self, customer_id):
        customer = self.repository.find(customer_id)
        if customer is None:
            raise NotFound("Customer not found")
        return customer

    def list(self, filters):
        total, rows = self.repository.list(filters)
        return {
            "items": [self.public(row) for row in rows],
            "page": filters.page,
            "page_size": filters.page_size,
            "total": total,
            "pages": (total + filters.page_size - 1) // filters.page_size,
        }

    def register(self, body, customer_id=None):
        customer = Customer() if customer_id is None else self.find(customer_id)
        customer.name = body.name
        customer.age = body.age
        customer.pan = body.pan.number
        customer.aadhaar = body.aadhaar.number
        return self.public(self.repository.save(customer))

    def delete(self, customer_id):
        self.repository.delete(self.find(customer_id))

    @staticmethod
    def public(customer):
        return PublicCustomer.model_validate(customer).model_dump()
