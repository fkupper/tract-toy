"""The JSON that the API receives and returns (Laravel: FormRequests + API Resources).

"| None" is a value that can be empty in the CSV files (R25).
"""

from pydantic import BaseModel

# Auth


class UserOption(BaseModel):
    id: int
    name: str
    finisher_name: str


class SignIn(BaseModel):
    user_id: int


class SignedIn(BaseModel):
    token: str
    user_name: str
    finisher_name: str


class ErrorMessage(BaseModel):
    detail: str


# Toys


class ToyItem(BaseModel):
    id: int
    toy_code: str
    name: str | None
    retail_price_cents: int | None
    units_per_year: int | None
    affected: bool


class SourceItem(BaseModel):
    supplier_id: str
    supplier_name: str | None
    supplier_toy_count: int  # how many of the finisher's toys use the supplier
    factory_id: str
    factory_name: str | None
    address_line: str | None
    city: str | None
    country: str | None
    unit_cost_cents: int | None
    flagged: bool  # the supplier is


class PartItem(BaseModel):
    part_id: str
    name: str | None
    quantity: int | None
    sources: list[SourceItem]


class ToyDetail(ToyItem):
    parts: list[PartItem]


# Suppliers


class SupplierItem(BaseModel):
    id: str
    name: str | None
    hq_country: str | None
    toy_count: int
    flagged: bool
