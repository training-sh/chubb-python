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

    def list(self, min_age):
        return [self.public(row) for row in self.repository.list(min_age)]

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
