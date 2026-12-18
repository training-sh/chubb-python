from pydantic import BaseModel, ConfigDict, Field


class PANCard(BaseModel):
    model_config = ConfigDict(extra="forbid")
    number: str = Field(pattern=r"^[A-Z]{5}[0-9]{4}[A-Z]$", examples=["TESTP1234Z"])


class AadhaarCard(BaseModel):
    model_config = ConfigDict(extra="forbid")
    number: str = Field(pattern=r"^[2-9][0-9]{11}$", examples=["234567890123"])


class Registration(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    name: str = Field(min_length=1, max_length=80, examples=["Demo Student"])
    age: int = Field(strict=True, ge=18, le=120, examples=[21])
    pan: PANCard
    aadhaar: AadhaarCard


class PublicCustomer(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    age: int


class CustomerPath(BaseModel):
    customer_id: int = Field(gt=0)
