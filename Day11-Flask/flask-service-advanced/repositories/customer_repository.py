from sqlalchemy import func, select

from models import Customer


class CustomerRepository:
    def __init__(self, session):
        self.session = session

    def find(self, customer_id):
        return self.session.get(Customer, customer_id)

    def list(self, filters):
        conditions = [Customer.age.between(filters.min_age, filters.max_age)]
        if filters.name:
            conditions.append(Customer.name.icontains(filters.name, autoescape=True))

        count = select(func.count()).select_from(Customer).where(*conditions)
        query = (
            select(Customer)
            .where(*conditions)
            .order_by(Customer.id)
            .offset((filters.page - 1) * filters.page_size)
            .limit(filters.page_size)
        )
        return self.session.scalar(count), self.session.scalars(query).all()

    def save(self, customer):
        self.session.add(customer)
        self.session.commit()
        return customer

    def delete(self, customer):
        self.session.delete(customer)
        self.session.commit()
