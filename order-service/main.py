import os

import httpx
from fastapi import FastAPI, Header
from fastapi.responses import JSONResponse

app = FastAPI(title="OrderService")

AUTH_URL = os.getenv("AUTH_URL", "http://localhost:8001")
PRODUCT_URL = os.getenv("PRODUCT_URL", "http://localhost:8002")

ORDERS: list[dict] = []


@app.post("/orders")
async def create_order(
    payload: dict,
    authorization: str | None = Header(default=None),
):
    # Проверяем авторизацию
    if not authorization:
        return JSONResponse(
            {"error": "unauthorized"},
            status_code=401,
        )

    async with httpx.AsyncClient() as client:
        # Проверяем доступность сервиса авторизации
        try:
            auth_response = await client.get(
                f"{AUTH_URL}/whoami",
                headers={"Authorization": authorization},
            )
        except httpx.RequestError:
            return JSONResponse(
                {"error": "auth service unavailable"},
                status_code=503,
            )

        if auth_response.status_code != 200:
            return JSONResponse(
                {"error": "unauthorized"},
                status_code=401,
            )

        # Проверяем наличие товара
        product_id = payload.get("productId")

        try:
            product_response = await client.get(
                f"{PRODUCT_URL}/products/{product_id}"
            )
        except httpx.RequestError:
            return JSONResponse(
                {"error": "product service unavailable"},
                status_code=503,
            )

        if product_response.status_code == 404:
            return JSONResponse(
                {"error": "product not found"},
                status_code=404,
            )

        if product_response.status_code != 200:
            return JSONResponse(
                {"error": "product service error"},
                status_code=502,
            )

        product = product_response.json()

        # Проверяем количество товара
        quantity = payload.get("qty")

        if (
            not isinstance(quantity, int)
            or isinstance(quantity, bool)
            or quantity <= 0
        ):
            return JSONResponse(
                {"error": "invalid quantity"},
                status_code=400,
            )

        if product.get("inStock", 0) < quantity:
            return JSONResponse(
                {"error": "not enough stock"},
                status_code=400,
            )

    # Создаем заказ
    order = {
        "order_id": len(ORDERS) + 1,
        "product_id": product_id,
        "quantity": quantity,
        "status": "created",
    }

    ORDERS.append(order)

    return JSONResponse(order, status_code=201)


@app.get("/orders")
async def list_orders():
    return {"orders": ORDERS}