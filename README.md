# Recipe Box API — secured

This is the recipe-box API **as it stands at the end of BE104**: real users with
hashed passwords, registration and login, JSON Web Tokens, ownership and admin
rules, and a `before_request` hook plus decorators that guard every protected
route in one place. Anonymous `DELETE /recipes/1` — the attack that opened BE104
Unit 2 — now gets a 401.

It is the **starting point for BE105**. If your own BE104 project works, keep
using it. If it doesn't, or you want a clean known-good baseline, clone this one.

It is deliberately still one file. Everything BE105 fixes is visible right here:

- `app.py` is a single file that does everything (BE105 Unit 1: package, application factory, blueprints).
- The database path, token lifetime, and secret handling are hard-coded or loaded ad hoc (Unit 1: configuration classes and environments).
- Every query is hand-written SQL (Unit 2: an ORM with migrations, plus caching and rate limiting).
- Every request waits its turn — one slow call blocks the whole thing (Unit 3: asyncio and async/await).
- Users and recipes live in the same process (Unit 4: microservices behind a gateway).

## Run it

```
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # then put a real secret in .env
python init_db.py
python app.py
```

Requires Python 3.10+. Generate a real secret with
`python -c "import secrets; print(secrets.token_hex(32))"`. The `.env` file is
gitignored — it must never be committed (`git check-ignore .env` prints the path
when it is ignored).

`init_db.py` seeds three demo accounts and three recipes (one private):

| username | password | role |
|---|---|---|
| admin | admin-pass-123 | admin |
| alice | alice-pass-123 | user |
| bob | bob-pass-123 | user |

## Try it

```
# log in and keep the token
curl -s -X POST http://127.0.0.1:5000/login -H "Content-Type: application/json" \
     -d '{"username": "alice", "password": "alice-pass-123"}'

# use it (paste the token from the response)
TOKEN=eyJ...
curl -s http://127.0.0.1:5000/me -H "Authorization: Bearer $TOKEN"
curl -s http://127.0.0.1:5000/recipes -H "Authorization: Bearer $TOKEN"
curl -s -X POST http://127.0.0.1:5000/recipes -H "Authorization: Bearer $TOKEN" \
     -H "Content-Type: application/json" \
     -d '{"title": "Toast", "ingredients": "bread", "is_public": false}'

# the old attack is dead
curl -i -X DELETE http://127.0.0.1:5000/recipes/1          # 401
```

## Endpoints

| Method | Path | Who | Success | Errors |
|---|---|---|---|---|
| POST | /register | anyone | 201 | 400 bad input · 409 username taken |
| POST | /login | anyone | 200 + token | 400 bad input · 401 wrong credentials (same message either way) |
| GET | /me | logged in | 200 | 401 |
| GET | /users | admin | 200 | 401 · 403 |
| GET | /recipes | anyone | 200 | |
| GET | /recipes/&lt;id&gt; | anyone (public) · owner or admin (private) | 200 | 401 anonymous on private · 403 not the owner · 404 |
| POST | /recipes | logged in | 201 | 400 · 401 · 409 duplicate title |
| PATCH | /recipes/&lt;id&gt; | owner or admin | 200 | 400 · 401 · 403 · 404 · 409 |
| DELETE | /recipes/&lt;id&gt; | owner or admin | 204 | 401 · 403 · 404 |

Rules the code enforces, in the order they run:

1. **`before_request`** reads the `Authorization: Bearer <token>` header once. No header → anonymous request. A header that is not `Bearer …`, a token that does not verify, or an expired token → **401**, on every route.
2. **`@login_required`** → 401 if the request is anonymous.
3. **`@admin_required`** → 403 if the user's role is not `admin`.
4. **Ownership**: on private reads, edits, and deletes the recipe's `user_id` must match the token's user, unless the user is an admin → otherwise **403**. `GET /recipes` shows public recipes to everyone, a user's own private recipes to that user, and everything to an admin.

Tokens are signed with `JWT_SECRET` (HS256), carry `sub`, `username`, `role`, `iat`, `exp`, and expire after 60 minutes. Logout is client-side: discard the token. Passwords are stored only as `werkzeug.security` hashes.

## Schema

```
users   (id, username UNIQUE, password_hash, role DEFAULT 'user')
recipes (id, title UNIQUE, ingredients, instructions, is_public, user_id → users.id)
```
## Running the app with Docker Compose (Flask API + Postgres)

This project includes a Docker Compose setup that runs the API and a PostgreSQL database together.

### 1. Environment setup

1. Copy the example env file:

   ```bash
   cp .env.example .env
   ```

2. Open `.env` and set:

   - `JWT_SECRET` — a secure random string
   - `INTERNAL_SERVICE_TOKEN` — any long random string
   - `SLOW_SERVICE_BASE_URL` — URL of the slow service (or leave as the default for local dev)
   - `TOKEN_TTL_MINUTES` — token lifetime in minutes

   For Postgres, make sure these are present (values can match the defaults below):

   ```bash
   POSTGRES_USER=art_api_user
   POSTGRES_PASSWORD=super-secret-password
   POSTGRES_DB=art_api_db
   POSTGRES_HOST=localhost   # overridden to "db" inside Docker
   POSTGRES_PORT=5432
   ```

`.env` is **gitignored** and must not be committed. `.env.example` should contain all required keys with safe placeholder values only.

---

### 2. Start the stack

From the project root:

```bash
docker compose up -d --build