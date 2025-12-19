import os
import pytest
from httpx import AsyncClient

os.environ["REDIS_URL"] = os.environ.get("REDIS_URL", "redis://localhost:6379/15")

from app.main import app  # noqa: E402


@pytest.mark.asyncio
async def test_crud_flow():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        # create
        r = await ac.post("/phones", json={"phone": "+79990001122", "address": "SPb, Nevsky 1"})
        assert r.status_code == 201
        assert r.json()["address"] == "SPb, Nevsky 1"

        # get
        r = await ac.get("/phones/+79990001122")
        assert r.status_code == 200
        assert r.json()["phone"] == "+79990001122"

        # conflict
        r = await ac.post("/phones", json={"phone": "+79990001122", "address": "Other"})
        assert r.status_code == 409

        # overwrite create
        r = await ac.post("/phones?overwrite=true", json={"phone": "+79990001122", "address": "Other"})
        assert r.status_code == 201

        # update
        r = await ac.put("/phones/+79990001122", json={"address": "Final address"})
        assert r.status_code == 200
        assert r.json()["address"] == "Final address"

        # delete
        r = await ac.delete("/phones/+79990001122")
        assert r.status_code == 204

        # get missing
        r = await ac.get("/phones/+79990001122")
        assert r.status_code == 404
