"""Deliberate mistakes. Compare Python execution with mypy."""
from dataclasses import dataclass


@dataclass
class Customer:
    name: str
    points: int


def double(points: int) -> int:
    return points * 2


def label(customer: Customer) -> str:
    return customer.points


def welcome(customer: Customer) -> str:
    return f"Hello, {customer.name}"


if __name__ == "__main__":
    count: int = "3"
    customer = Customer("Asha", 10)
    print("count:", repr(count))
    print("double:", repr(double("3")))
    print("label:", repr(label(customer)))
    try:
        print(welcome({"name": "Asha"}))
    except AttributeError as error:
        print("Runtime error:", error)
