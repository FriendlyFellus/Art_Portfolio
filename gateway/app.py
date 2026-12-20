from flask import Flask, jsonify, request
import os
import asyncio
import time

import httpx

MY_URLS = [
    "http://127.0.0.1:5002/recipes/mine",
    "http://127.0.0.1:5002/recipes/mine/favorites",
]

def create_app():
    app = Flask(__name__)

    start = time.perf_counter()

    async def fetch_with_timeout(client, url, headers):
        try:
            return await asyncio.wait_for(client.get(url, headers=headers), timeout=2.0)
        except asyncio.TimeoutError:
            return None
    
    @app.get("/gateway-health")
    def gateway_health():
        return jsonify({"service": "gateway"}), 200

    @app.get("/mine/all")
    async def mine_all():
        headers = {"X-Internal-Service-Token": os.environ.get("INTERNAL_SERVICE_TOKEN")}
        auth = request.headers.get("Authorization")
        if auth:
            headers["Authorization"] = auth

        async with httpx.AsyncClient() as client:
            responses = await asyncio.gather(
                fetch_with_timeout(client, MY_URLS[0], headers),
                fetch_with_timeout(client, MY_URLS[1], headers),
            )
            resp1, resp2 = responses

            # recipes part (resp1)
            if resp1 is not None and resp1.status_code == 200:
                recipes = resp1.json()
                recipes_status = "ok"
            else:
                recipes = None
                recipes_status = "recipes_unavailable"

            # favorites part (resp2)
            if resp2 is not None and resp2.status_code == 200:
                favorites = resp2.json()
                favorites_status = "ok"
            else:
                favorites = None
                favorites_status = "favorites_unavailable"

            return {
                "recipes": recipes,
                "favorites": favorites,
                "recipes_status": recipes_status,
                "favorites_status": favorites_status,
            }, 200
    return app