from sqlalchemy import select

from models import Customer


class CustomerRepository:
    def __init__(self, session):
        self.session = session

    def find(self, customer_id):
        return self.session.get(Customer, customer_id)

    def list(self, min_age):
        query = select(Customer).where(Customer.age >= min_age).order_by(Customer.id)
        return self.session.scalars(query).all()

    def save(self, customer):
        self.session.add(customer)
        self.session.commit()
        return customer

    def delete(self, customer):
        self.session.delete(customer)
        self.session.commit()
