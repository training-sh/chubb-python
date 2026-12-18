from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .customer import PublicCustomer


class Filters(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    min_age: int = Field(default=18, ge=18, le=120)
    max_age: int = Field(default=120, ge=18, le=120)
    name: str | None = Field(default=None, min_length=1, max_length=80)
    page: int = Field(default=1, ge=1, le=1_000_000)
    page_size: int = Field(default=10, ge=1, le=100)

    @model_validator(mode="after")
    def check_range(self) -> Self:
        if self.min_age > self.max_age:
            raise ValueError("min_age must not exceed max_age")
        return self


class CustomerPage(BaseModel):
    items: list[PublicCustomer]
    page: int
    page_size: int
    total: int
    pages: int
