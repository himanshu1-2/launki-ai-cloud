import os

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Request

from ..schemas.product import Product, ProductSearchResponse

from ..services.product import (
    ProductNotFoundError,
    ProductProviderError,
    ProductProviderTimeout,
    ProductService,
)

router = APIRouter(
    prefix="/api/products",
    tags=["products"],
)


def get_product_service(request: Request) -> ProductService:
    client = request.app.state.product_http_client

    return ProductService(
        client=client,
        base_url=os.getenv(
            "DUMMYJSON_BASE_URL",
            "https://dummyjson.com",
        ),
    )


def handle_provider_error(exc: Exception):
    if isinstance(exc, ProductProviderTimeout):
        raise HTTPException(
            status_code=504,
            detail="Product provider timed out",
        )

    raise HTTPException(
        status_code=502,
        detail="Product provider is unavailable",
    )


@router.get(
    "/search",
    response_model=ProductSearchResponse,
    operation_id="search_products",
    summary="Search products",
)
async def search_products(
    q: str = Query(..., min_length=2, max_length=100),
    limit: int = Query(10, ge=1, le=20),
    skip: int = Query(0, ge=0),
    service: ProductService = Depends(get_product_service),
):
    try:
        return await service.search_products(
            query=q,
            limit=limit,
            skip=skip,
        )

    except ProductProviderError as exc:
        handle_provider_error(exc)

    except ProductProviderTimeout as exc:
        handle_provider_error(exc)


@router.get(
    "/{product_id}",
    response_model=Product,
    operation_id="get_product_by_id",
    summary="Retrieve product by ID",
)
async def get_product(
    product_id: int = Path(..., ge=1),
    service: ProductService = Depends(get_product_service),
):
    try:
        return await service.get_product(product_id)

    except ProductNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Product not found",
        )

    except ProductProviderError as exc:
        handle_provider_error(exc)

    except ProductProviderTimeout as exc:
        handle_provider_error(exc)
