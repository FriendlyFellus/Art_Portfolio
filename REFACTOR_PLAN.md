\# Refactor plan for Recipe Box



\## 1. Responsibilities in current app.py



\- App initialization (Flask setup)

\- Configuration (e.g. DATABASE, JWT secret usage)

\- Data access / persistence (SQLite queries)

\- Auth behavior (login, register, JWT handling)

\- Routes / endpoints (paths for recipes, auth, etc.)

\- Request middleware / hooks (before\_request, checks)



\## 2. Target package layout



\- wsgi.py  (entry point)

\- requirements.txt

\- .env

\- .env.example

\- instance/

&#x20; - recipes.db



\- app/

&#x20; - \_\_init\_\_.py              (app initialization)

&#x20; - config.py                (configuration classes / settings)

&#x20; - db.py                    (database connection helpers)

&#x20; - models.py                (data models, if needed later)



&#x20; - auth/

&#x20;   - \_\_init\_\_.py

&#x20;   - routes.py             (auth endpoints: login, register)

&#x20;   - services.py           (auth logic, token handling)

&#x20;   - data.py               (auth-related DB queries)



&#x20; - recipes/

&#x20;   - \_\_init\_\_.py

&#x20;   - routes.py             (recipe endpoints)

&#x20;   - services.py           (recipe business rules)

&#x20;   - data.py               (recipe DB queries)



&#x20; - middleware/

&#x20;   - \_\_init\_\_.py

&#x20;   - auth\_middleware.py    (before\_request checks, etc.)



\## 3. Public contract acceptance list



\- GET `/` returns JSON with keys: message, login, register, recipes; status 200

\- POST `/register` with a new username and valid password returns 201 and creates user

\- POST `/register` with existing username returns 400 with error message

\- POST `/login` with valid credentials returns 200 and a JWT token

\- POST `/login` with invalid credentials returns 401

\- GET `/recipes` without token returns 401

\- GET `/recipes` with valid user token returns 200 and that user’s recipes

\- POST `/recipes` with valid user token and valid body creates recipe, returns 201

\- etc…



\## 4. Counts

\- Distinct responsibilities in app.py: 

\- Acceptance-list items: 

