When I call the same slow HTTP endpoint multiple times (like the three nutrition URLs on the slow service), using async + httpx.AsyncClient + asyncio.gather is worth it.


On my machine:


3 sequential sync requests took about 3.3 seconds
3 async requests with asyncio.gather took about 1.3 seconds

This shows that async helps overlap network waiting time for I/O‑bound HTTP calls.

It does not make the server itself faster or help with heavy CPU work.

Services own tables of their own name.
No ORM relationships for ownership.
Ownership is recipe.owner_id