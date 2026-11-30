"""Thin async client for the Fast Foodie FastAPI backend."""

import os

import httpx

from exceptions import OrderRejected


def _detail(resp: httpx.Response) -> str:
    try:
        detail = resp.json()["detail"]
    except (ValueError, KeyError, TypeError):
        return "invalid order"
    if isinstance(detail, list):
        return "; ".join(str(e.get("msg", "invalid")) for e in detail)
    return str(detail)


class BackendAPIHelper:
    def __init__(self) -> None:
        self._client = httpx.AsyncClient(
            base_url=os.environ["FASTFOODIE_API_URL"],
            headers={"X-API-Key": os.environ["FASTFOODIE_API_KEY"]},
            timeout=10,
        )

    async def get_menu(self) -> dict:
        resp = await self._client.get("/menu")
        resp.raise_for_status()
        return resp.json()

    async def create_order(self, payload: dict) -> dict:
        resp = await self._client.post("/orders", json=payload)
        if resp.status_code in (400, 422):
            raise OrderRejected(_detail(resp))
        resp.raise_for_status()
        return resp.json()

    async def get_order(self, order_id: int) -> dict | None:
        """Fetch an order from the DB. Returns None if it does not exist."""
        resp = await self._client.get(f"/orders/{order_id}")
        if resp.status_code == 404:
            return None
        resp.raise_for_status()
        return resp.json()

    async def update_order_items(self, order_id: int, items: list[dict]) -> dict:
        """Replace the items of a pending order. Backend recomputes prices."""
        resp = await self._client.patch(f"/orders/{order_id}", json={"items": items})
        if resp.status_code in (400, 404, 422):
            raise OrderRejected(_detail(resp))
        resp.raise_for_status()
        return resp.json()

    async def cancel_order(self, order_id: int) -> dict:
        resp = await self._client.post(f"/orders/{order_id}/cancel")
        if resp.status_code in (400, 404, 422):
            raise OrderRejected(_detail(resp))
        resp.raise_for_status()
        return resp.json()

    async def aclose(self) -> None:
        await self._client.aclose()
