
from pydantic import BaseModel, ConfigDict, Field


class Product(BaseModel):
    model_config = ConfigDict(
        extra="ignore",
        populate_by_name=True,
    )

    id: int
    title: str
    description: str
    category: str
    price: float

    discount_percentage: float | None = Field(
        default=None,
        alias="discountPercentage",
    )

    rating: float | None = None
    stock: int | None = None
    brand: str | None = None

    availability_status: str | None = Field(
        default=None,
        alias="availabilityStatus",
    )

    thumbnail: str | None = None


class ProductSearchResponse(BaseModel):
    products: list[Product]
    total: int
    skip: int
    limit: int
