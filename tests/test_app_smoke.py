"""Smoke-проверка: приложение собирается и отдаёт OpenAPI без поднятой БД."""

import httpx
import pytest

from app.core.factory import create_app


@pytest.fixture(scope="module")
def app():
    return create_app()


@pytest.fixture
async def client(app):
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as http:
        yield http


def test_app_builds_with_expected_metadata(app) -> None:
    assert app.title == "WMS API"


def test_openapi_exposes_core_routes(app) -> None:
    paths = set(app.openapi()["paths"])

    assert {"/api/health", "/api/auth/login", "/api/auth/register"} <= paths
    # Основные сущности склада представлены в API.
    assert any(p.startswith("/api/products") for p in paths)
    assert any(p.startswith("/api/purchase-orders") for p in paths)
    assert any(p.startswith("/api/shipments") for p in paths)


async def test_openapi_json_is_served(client: httpx.AsyncClient) -> None:
    response = await client.get("/openapi.json")

    assert response.status_code == 200
    assert response.json()["info"]["title"] == "WMS API"


async def test_swagger_ui_is_served(client: httpx.AsyncClient) -> None:
    response = await client.get("/docs")

    assert response.status_code == 200
    assert "swagger" in response.text.lower()
