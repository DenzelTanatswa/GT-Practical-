import httpx
import pytest

from app import database
from app.main import app



@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.mark.anyio
async def test_health_returns_ok_when_database_is_available(monkeypatch) -> None:
    monkeypatch.setattr(database, "ping", lambda: None)

    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        response = await client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.anyio
async def test_transfer_amount_below_minimum_returns_400(monkeypatch) -> None:
    def unexpected_database_call(*args, **kwargs):
        raise AssertionError("invalid input should be rejected before database access")

    monkeypatch.setattr(database, "create_transfer", unexpected_database_call)

    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        response = await client.post(
            "/transfers",
            json={"customerId": 1, "recipientId": 1, "amount": "9.99"},
        )

    assert response.status_code == 400
    assert "amount" in response.json()["detail"]


@pytest.mark.anyio
async def test_missing_transfer_returns_404(monkeypatch) -> None:
    monkeypatch.setattr(database, "get_transfer", lambda transfer_id: None)

    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        response = await client.get("/transfers/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Transfer not found"
