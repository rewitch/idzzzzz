
import importlib.util
from pathlib import Path

import httpx
from fastapi.testclient import TestClient


ROOT = Path(__file__).resolve().parent.parent


def load_app(service_name):
    file_path = ROOT / service_name / "main.py"
    spec = importlib.util.spec_from_file_location(
        f"{service_name.replace('-', '_')}_module",
        file_path,
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# AUTH SERVICE

def test_login_should_use_post():
    module = load_app("auth-service")
    client = TestClient(module.app)

    response = client.post(
        "/login",
        json={"email": "alice@example.com", "password": "alice123"},
    )

    assert response.status_code == 200


def test_invalid_login_should_return_401():
    module = load_app("auth-service")
    client = TestClient(module.app)

    response = client.post(
        "/login",
        json={"email": "alice@example.com", "password": "wrong"},
    )

    assert response.status_code == 401


def test_whoami_without_token_should_return_401():
    module = load_app("auth-service")
    client = TestClient(module.app)

    response = client.get("/whoami")

    assert response.status_code == 401


# PRODUCT SERVICE

def test_product_price_should_be_numeric():
    module = load_app("product-service")
    client = TestClient(module.app)

    response = client.get("/products")

    assert response.status_code == 200

    for product in response.json()["items"]:
        assert isinstance(product["price"], (int, float))


def test_missing_product_should_return_404():
    module = load_app("product-service")
    client = TestClient(module.app)

    response = client.get("/products/999")

    assert response.status_code == 404


# ORDER SERVICE

def test_order_without_token_should_be_rejected(monkeypatch):
    module = load_app("order-service")

    async def fake_get(self, url, **kwargs):
        request = httpx.Request("GET", url)
        return httpx.Response(
            401,
            request=request,
            json={"error": "unauthorized"},
        )

    monkeypatch.setattr(httpx.AsyncClient, "get", fake_get)

    client = TestClient(module.app)
    response = client.post(
        "/orders",
        json={"productId": 100, "qty": 1},
    )

    assert response.status_code == 401


def test_order_for_missing_product_should_be_rejected(monkeypatch):
    module = load_app("order-service")

    async def fake_get(self, url, **kwargs):
        request = httpx.Request("GET", url)

        if "/whoami" in url:
            return httpx.Response(
                200,
                request=request,
                json={"email": "alice@example.com"},
            )

        return httpx.Response(
            404,
            request=request,
            json={"message": "not found"},
        )

    monkeypatch.setattr(httpx.AsyncClient, "get", fake_get)

    client = TestClient(module.app)
    response = client.post(
        "/orders",
        headers={"Authorization": "Bearer fake-token"},
        json={"productId": 999, "qty": 1},
    )

    assert response.status_code == 404
def test_order_with_invalid_quantity_should_be_rejected(monkeypatch):
    module = load_app("order-service")

    async def fake_get(self, url, **kwargs):
        request = httpx.Request("GET", url)

        if "/whoami" in url:
            return httpx.Response(
                200,
                request=request,
                json={"email": "alice@example.com"},
            )

        return httpx.Response(
            200,
            request=request,
            json={
                "product_id": 100,
                "name": "Keyboard",
                "price": 59.99,
                "inStock": 5,
            },
        )

    monkeypatch.setattr(httpx.AsyncClient, "get", fake_get)

    client = TestClient(module.app)
    response = client.post(
        "/orders",
        headers={"Authorization": "Bearer fake-token"},
        json={"productId": 100, "qty": -1},
    )

    assert response.status_code == 400
def test_order_quantity_exceeding_stock_should_be_rejected(monkeypatch):
    module = load_app("order-service")

    async def fake_get(self, url, **kwargs):
        request = httpx.Request("GET", url)

        if "/whoami" in url:
            return httpx.Response(
                200,
                request=request,
                json={"email": "alice@example.com"},
            )

        return httpx.Response(
            200,
            request=request,
            json={
                "product_id": 100,
                "name": "Keyboard",
                "price": 59.99,
                "inStock": 5,
            },
        )

    monkeypatch.setattr(httpx.AsyncClient, "get", fake_get)

    client = TestClient(module.app)
    response = client.post(
        "/orders",
        headers={"Authorization": "Bearer fake-token"},
        json={"productId": 100, "qty": 6},
    )

    assert response.status_code == 400
def test_order_when_auth_service_unavailable_should_return_503(monkeypatch):
    module = load_app("order-service")

    async def fake_get(self, url, **kwargs):
        raise httpx.ConnectError("Auth service unavailable")

    monkeypatch.setattr(httpx.AsyncClient, "get", fake_get)

    client = TestClient(module.app)
    response = client.post(
        "/orders",
        headers={"Authorization": "Bearer fake-token"},
        json={"productId": 100, "qty": 1},
    )

    assert response.status_code == 503
    