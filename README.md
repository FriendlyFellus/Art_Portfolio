# Art Portfolio API

A Flask API for an art portfolio. Anyone can browse artworks. Signed-in artists
create, edit and delete their own work and mark favorites. Admins can also edit
or delete any artwork and list users.

Runs with Docker Compose (API + PostgreSQL). The live version runs on Render
with a Neon Postgres database.

## Features

- Public, paginated artwork browsing
- JWT authentication (`Authorization: Bearer <token>`)
- Artist-owned create, update and delete; admins can manage any artwork
- Favorites and a "my artworks" list
- Admin-only user listing (`/admin/users`)
- Schema migrations with Flask-Migrate (Alembic)

## Requirements

- Docker Desktop (includes Docker Compose)
- Run every `docker compose` command from the project root, the folder that
  contains `docker-compose.yml`

## 1. Environment variables

Copy the example file, then edit it:

```
copy .env.example .env        # Windows cmd
cp .env.example .env          # macOS / Linux / Git Bash
```

| Variable | Purpose |
|---|---|
| `JWT_SECRET` | Signs login tokens. Use a long random value. The app will not start without it. |
| `INTERNAL_SERVICE_TOKEN` | Shared secret for internal helpers. The app will not start without it. |
| `TOKEN_TTL_MINUTES` | Token lifetime in minutes (default 60). |
| `SLOW_SERVICE_BASE_URL` | URL of the slow helper service. Only needed if you use it. |
| `POSTGRES_USER` | Database user. Postgres creates it on first start. |
| `POSTGRES_PASSWORD` | Database password. |
| `POSTGRES_DB` | Database name. |
| `POSTGRES_HOST` | `localhost` for local runs. Compose overrides it to `db`. |
| `POSTGRES_PORT` | `5432` |

Generate a secret with:

```
python -c "import secrets; print(secrets.token_hex(32))"
```

Example `.env` (placeholders only, never commit real values):

```
JWT_SECRET=replace-with-a-long-random-value
INTERNAL_SERVICE_TOKEN=replace-with-another-long-random-value
TOKEN_TTL_MINUTES=60
SLOW_SERVICE_BASE_URL=http://127.0.0.1:5001
POSTGRES_USER=art_api_user
POSTGRES_PASSWORD=change-me
POSTGRES_DB=art_api_db
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
```

`.env` is gitignored and must never be committed.

How the app picks a database: if `POSTGRES_USER`, `POSTGRES_PASSWORD`,
`POSTGRES_DB` and `POSTGRES_HOST` are all set, it uses Postgres. Otherwise it
falls back to SQLite using `DATABASE_PATH`. If neither is set, startup fails
with "No database configured". Tests always use SQLite.

## 2. Start the stack

```
docker compose up -d --build
docker compose ps
```

`docker compose ps` should show `db` as `healthy` and `api` as `Up`.

- `db` is Postgres 16. Its data lives in the named volume `pgdata`.
- `api` runs Gunicorn (`wsgi:app`) on port 8000 inside the container.
- The API is at **http://localhost:5005**. If that port is taken, change the
  left side of `"5005:8000"` in `docker-compose.yml`.

## 3. Run migrations

A new database is empty. Create the tables once after the first start:

```
docker compose exec api flask db upgrade
```

You should see `Running upgrade  -> 4ceff64fe3d5, initial schema`. Confirm the
tables exist (use the user and database names from your `.env`):

```
docker compose exec db psql -U art_api_user -d art_api_db -c "\dt"
```

Expected: `users`, `artworks`, `favorites`, `alembic_version`.

Run `flask db upgrade` again whenever you pull new migrations.

## 4. Verify it works

These are Windows `cmd` commands. On bash, wrap the JSON in single quotes
instead of escaping the double quotes.

Browse artworks (public, no token). A fresh database returns `200` and
`"total":0`:

```
curl -i http://localhost:5005/artworks
```

Register (expect `201`). The username must be 3 to 32 characters and the
password 8 to 128. A second run returns `409` because the username exists:

```
curl -i -X POST http://localhost:5005/register -H "Content-Type: application/json" -d "{\"username\":\"testartist\",\"password\":\"Passw0rd!\"}"
```

Log in (expect `200` and a `token`):

```
curl -i -X POST http://localhost:5005/login -H "Content-Type: application/json" -d "{\"username\":\"testartist\",\"password\":\"Passw0rd!\"}"
```

Create an artwork. Replace `PASTE_TOKEN` with the token from login. Expect `201`:

```
curl -i -X POST http://localhost:5005/artworks -H "Content-Type: application/json" -H "Authorization: Bearer PASTE_TOKEN" -d "{\"title\":\"Sunset\",\"description\":\"Oil on canvas\",\"image_path\":\"sunset.jpg\"}"
```

Browse again. The artwork is listed with `"total":1`:

```
curl -i http://localhost:5005/artworks
```

Auth is enforced. Creating without a token returns `401`:

```
curl -i -X POST http://localhost:5005/artworks -H "Content-Type: application/json" -d "{\"title\":\"x\",\"description\":\"x\",\"image_path\":\"x.jpg\"}"
```

Rate limits apply (register 3 per minute, login 5 per minute). If you run these
steps repeatedly and get `429`, wait a minute and retry.

## 5. Check that data persists

```
docker compose down
docker compose up -d
curl -i http://localhost:5005/artworks
```

The artwork is still listed, because the data lives in the `pgdata` volume and
`docker compose down` keeps volumes.

## Endpoints

| Method | Path | Who | Success | Errors |
|---|---|---|---|---|
| POST | `/register` | anyone | 201 | 400 bad input, 409 username taken, 429 |
| POST | `/login` | anyone | 200 + token | 400, 401, 429 |
| GET | `/profile` | logged in | 200 | 401, 404 |
| PATCH | `/profile` | logged in | 200 | 400, 401, 409 |
| GET | `/admin/users` | admin | 200 | 401, 403 |
| GET | `/artworks` | anyone | 200 (paginated) | 400 bad page values |
| GET | `/artworks/<id>` | anyone | 200 | 404 |
| POST | `/artworks` | logged in | 201 | 400, 401 |
| PATCH | `/artworks/<id>` | owner or admin | 200 | 400, 401, 403, 404 |
| DELETE | `/artworks/<id>` | owner or admin | 204 | 401, 403, 404 |
| GET | `/artworks/mine` | logged in | 200 | 401 |
| POST | `/artworks/<id>/favorite` | logged in | 201 | 401, 404, 429 |
| DELETE | `/artworks/<id>/favorite` | logged in | 204 | 401, 404, 429 |
| GET | `/artworks/mine/favorites` | logged in | 200 | 401 |

Rules:

- Usernames are 3 to 32 characters. Passwords are 8 to 128 characters.
- `/artworks` takes `?page=` (default 1) and `?per_page=` (default 10, max 50).
- Creating an artwork needs `title`, `description` and `image_path`.
- Rate limits: register 3 per minute, login 5 per minute, favorite and
  unfavorite 10 per minute. Going over returns `429`.

Errors use one JSON shape:

```
{"error": {"code": "authentication_required", "message": "Authentication required."}}
```

Tokens are HS256 JWTs signed with `JWT_SECRET` and expire after
`TOKEN_TTL_MINUTES`. A missing, invalid or expired token on a protected route
returns `401`.

## Admin accounts

Registration always creates a normal user, so there is no API call that creates
an admin. To promote a user, update the database directly:

```
docker compose exec db psql -U art_api_user -d art_api_db -c "UPDATE users SET role='admin' WHERE username='testartist';"
```

Log in again afterward, because the role is stored in the token.

## Project layout

```
app/                 app factory (create_app), config, extensions
artworks_service/    artwork models, routes, helpers, service functions
users_service/       user models and auth routes
migrations/          Alembic migrations (flask db ...)
wsgi.py              Gunicorn entry point (wsgi:app)
Dockerfile           API image
docker-compose.yml   API + Postgres
```

## Useful commands

| Command | What it does |
|---|---|
| `docker compose up -d --build` | Build and start everything |
| `docker compose ps` | Show container status |
| `docker compose logs api` | Show API logs |
| `docker compose exec api flask db upgrade` | Apply migrations |
| `docker compose down` | Stop and remove containers, keep data |
| `docker compose down -v` | Stop and **delete all data** (removes `pgdata`) |

## Changing the database schema

After editing a model, generate a migration, review it, and apply it:

```
flask db migrate -m "describe the change"
flask db upgrade
```

Read the generated file in `migrations/versions/` before committing it, and
commit it together with the code that needs it.

## Troubleshooting

- **`no configuration file provided: not found`**: you are not in the project
  root. `cd` into it and rerun.
- **`port is already allocated`**: another program uses host port 5005. Change
  the left side of the `ports` mapping.
- **`relation "artworks" does not exist`**: migrations have not run on that
  database. Run `docker compose exec api flask db upgrade`.
- **App exits with `INTERNAL_SERVICE_TOKEN is not set` or
  `JWT_SECRET must be set`**: add the missing value to `.env`.
- **`No database configured`**: set all four of `POSTGRES_USER`,
  `POSTGRES_PASSWORD`, `POSTGRES_DB` and `POSTGRES_HOST` in `.env`.
- **Changes to code or migrations are ignored**: the image copies files at
  build time. Rebuild with `docker compose up -d --build`.
- **`429` responses**: you hit a rate limit. Wait a minute.

## Deployment (Render + Neon)

The live API runs on Render using the Dockerfile, with a Neon Postgres database.

1. Create a Neon database and note the user, password, database name and host.
2. On Render, create a web service from this repo (Docker) and set
   `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, `POSTGRES_HOST`,
   `POSTGRES_PORT=5432`, `JWT_SECRET` and `INTERNAL_SERVICE_TOKEN`.
   Use new random secrets, not your local ones. Do not set `DATABASE_PATH`.
3. Neon requires SSL. The app adds `sslmode=require` automatically for any
   Postgres host other than `localhost` or `db`.
4. Apply migrations to Neon once, from your machine: set the same `POSTGRES_*`
   values in your terminal (never in `.env`), then run `flask db upgrade`.
5. Check the live app. A fresh database returns `200` and `"total":0`:

```
curl -i https://art-portfolio-cs5r.onrender.com/artworks
```

Render's free tier sleeps when idle, so the first request after a pause can take
30 to 60 seconds.