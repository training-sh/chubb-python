from fastapi import FastAPI, HTTPException, Path, Query
from pydantic import BaseModel, Field

app = FastAPI(
    title="Customer Registry",
    description="Register customers and retrieve their records.",
    version="1.0.0",
    openapi_tags=[{"name": "Customers", "description": "Search and registration"}],
)


class Signup(BaseModel):
    name: str = Field(min_length=2, examples=["Meera"])
    age: int = Field(ge=18, examples=[28])


class Customer(Signup):
    id: int


class ErrorMessage(BaseModel):
    detail: str


customers = {
    1: Customer(id=1, name="Asha", age=24),
    2: Customer(id=2, name="Ravi", age=35),
}


@app.get("/customers", tags=["Customers"], summary="List customers",
         response_model=list[Customer])
def list_customers(min_age: int = Query(18, ge=18, description="Inclusive age limit")):
    """Return customers whose age is at least min_age."""
    return [c for c in customers.values() if c.age >= min_age]


@app.get("/customers/{customer_id}", tags=["Customers"], summary="Find a customer",
         response_model=Customer,
         responses={404: {"model": ErrorMessage, "description": "Unknown customer ID"}})
def get_customer(customer_id: int = Path(..., ge=1, description="Registration ID")):
    if customer_id not in customers:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customers[customer_id]


@app.post("/customers", tags=["Customers"], summary="Register a customer",
          response_model=Customer, status_code=201)
def register_customer(data: Signup):
    """Assign the next ID and return the saved customer."""
    new_id = max(customers, default=0) + 1
    customer = Customer(id=new_id, **data.model_dump())
    customers[new_id] = customer
    return customer
