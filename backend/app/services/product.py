
import httpx
from pydantic import ValidationError

from ..schemas.product import Product, ProductSearchResponse


class ProductNotFoundError(Exception):
    pass


class ProductProviderTimeout(Exception):
    pass


class ProductProviderError(Exception):
    pass


class ProductService:

    def __init__(
        self,
        client: httpx.AsyncClient,
        base_url: str = "https://dummyjson.com",
    ):
        self.client = client
        self.base_url = base_url.rstrip("/")

    async def _get(self, path: str, params=None):
        try:
            response = await self.client.get(
                f"{self.base_url}{path}",
                params=params,
            )

        except httpx.TimeoutException as exc:
            raise ProductProviderTimeout() from exc

        except httpx.RequestError as exc:
            raise ProductProviderError() from exc

        if response.status_code == 404:
            raise ProductNotFoundError()

        if response.status_code != 200:
            raise ProductProviderError()

        try:
            return response.json()
        except ValueError as exc:
            raise ProductProviderError() from exc

    async def get_product(self, product_id: int) -> Product:
        data = await self._get(f"/products/{product_id}")

        try:
            return Product.model_validate(data)
        except ValidationError as exc:
            raise ProductProviderError() from exc

    async def search_products(
        self,
        query: str,
        limit: int = 10,
        skip: int = 0,
    ) -> ProductSearchResponse:

        data = await self._get(
            "/products/search",
            params={
                "q": query,
                "limit": limit,
                "skip": skip,
            },
        )

        try:
            return ProductSearchResponse.model_validate(data)
        except ValidationError as exc:
            raise ProductProviderError() from exc
