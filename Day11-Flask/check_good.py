"""Corrected customer example with explicit runtime validation."""
from dataclasses import dataclass


@dataclass
class Customer:
    name: str
    points: int


def double(points: int) -> int:
    return points * 2


def label(customer: Customer) -> str:
    return str(customer.points)


def welcome(customer: Customer) -> str:
    return f"Hello, {customer.name}"


def require_customer(value: object) -> Customer:
    if not isinstance(value, Customer):
        raise TypeError(f"Expected Customer, got {type(value).__name__}")
    return value


if __name__ == "__main__":
    count: int = int("3")
    customer = Customer("Asha", 10)
    print("count:", repr(count))
    print("double:", repr(double(count)))
    print("label:", repr(label(customer)))
    print(welcome(require_customer(customer)))
    try:
        print(require_customer({"name": "Asha"}))
    except TypeError as error:
        print("Rejected input:", error)
