# Start-Up Guide — AI Codebase Investigator

This project has **three moving parts**:

| Part | What it is | Always runs where? |
|---|---|---|
| **PostgreSQL + pgvector** | Database (tables + vector embeddings) | **Docker** — in BOTH methods |
| **FastAPI backend** | REST API + indexing workers (port `8000`) | Local venv (Method A) or Docker (Method B) |
| **Streamlit frontend** | Web UI (port `8501`) | Local venv (Method A) or Docker (Method B) |

Two ways to run it:

- **Method A — Local (development):** Postgres in Docker, backend + frontend on your machine.
- **Method B — Full Docker:** one command builds all three containers.

---

## 0. Prerequisites

| Tool | Version | Check command |
|---|---|---|
| Docker Desktop / Docker Engine | 20.10+ (with Compose v2) | `docker --version` and `docker compose version` |
| Git | any recent | `git --version` |
| Python (backend) | **3.11, 3.12 (recommended), 3.13 or 3.14** | `python --version` |
| Python (Streamlit) | **3.10+** (3.14 is fine) | `python --version` |
| pip | recent | `python -m pip --version` |

> Only Method A needs Python installed locally. Method B needs only Docker.

**About Python versions (read this if you are on Python 3.14):** the backend has a few
*compiled* dependencies (`psycopg2-binary`, `pydantic-core`, `tree-sitter`).
The shipped `requirements.txt` pins **prebuilt-wheel versions per Python version**, so a
plain `pip install -r requirements.txt` works on 3.11–3.14 **without** any C/C++ or Rust
compilers. If you see `Microsoft Visual C++ 14.0 or greater is required`, you are using an
**old requirements.txt** with a Python that has no wheels for it — see Troubleshooting.
If your only Python is the Anaconda `base` interpreter, the most predictable choice is a
fresh 3.12 env: `conda create -n aci python=3.12 -y` then use that Python instead of the venv steps.

**Folder map** (start every step from the project root — the folder that contains `docker-compose.yml`):

```
AI Codebase Investigator/
├── docker-compose.yml      ← all three services (postgres, backend, streamlit)
├── backend/                ← FastAPI app, Dockerfile, requirements.txt, alembic/, tests/
└── Streamlit/              ← Streamlit app, Dockerfile, requirements.txt, .streamlit/
```

---

# Method A — Local backend + frontend (Postgres in Docker)

Use this for development: you edit code, restart servers, run tests.

## A.1 — Start PostgreSQL in Docker

From the **project root**:

```bash
docker compose up -d postgres
docker compose ps          # wait until postgres shows "healthy"
```

Postgres details (already wired up in `docker-compose.yml`):

- Image: `pgvector/pgvector:pg16` (pgvector extension included)
- User `user`, password `password`, database `codebase_investigator`
- **Host port `5433`** → container port `5432`  ← remember this port
- Data persists in `./Docker Volume/postgres_data`

## A.2 — Run the backend (FastAPI)

Open **terminal 1** and run the block for **your OS only** (don't paste both activation lines):

**Windows PowerShell:**

```powershell
cd backend                              # from the project root
python -m venv .venv
.venv\Scripts\activate                  # PowerShell
# (plain CMD instead:  .venv\Scripts\activate.bat )
python -m pip install --upgrade pip     # "python -m pip", not bare "pip"
pip install -r requirements.txt
copy .env.example .env
```

**macOS / Linux:**

```bash
cd backend                              # from the project root
python3 -m venv .venv
source .venv/bin/activate               # macOS / Linux only
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

Open `backend/.env` and:

1. Change the port in `DATABASE_URL` from `5432` to **`5433`** (the Docker host port):

   ```
   DATABASE_URL=postgresql://user:password@localhost:5433/codebase_investigator
   ```

2. Add your Gemini key (optional — see "What works without API keys" below):
   Gemini is the **default provider** for both chat answers and embeddings — you only
   need the key:

   ```
   GEMINI_API_KEY=AIza...
   ```

   (`LLM_PROVIDER` / `EMBEDDING_PROVIDER` already default to `gemini` —
   only touch them if you deliberately switch to OpenAI. With OpenAI you'd set
   `OPENAI_API_KEY` and change both providers to `openai`.)

> Not every Windows install maps `python` to the version you expect. Check inside
> the activated venv: `python --version` — it must be 3.11–3.14. If your launcher
> offers multiple versions, create the venv with a specific one, e.g.
> `py -3.12 -m venv .venv` or `conda create -n aci python=3.12 -y`.

Create the schema (runs once — creates the pgvector extension + all 11 tables):

```bash
alembic upgrade head
```

Start the API server:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Verify it (leave the server running; use a new terminal):

```bash
curl http://localhost:8000/health
# → {"status":"ok"}
```

Interactive API docs are at **http://localhost:8000/docs**.

### Run the backend tests

From `backend/` (venv active, Postgres running):

```bash
pytest tests/unit -q        # ~1s  — no database needed (83 tests)
pytest tests -q             # ~45s — needs Docker Postgres up  (134 tests)
```

> `tests/api` + `tests/integration` truncate database tables as part of their
> fixtures. Run them on a dev database, not one holding data you care about.

## A.3 — Run the frontend (Streamlit)

Open **terminal 2** (new terminal, backend keeps running in terminal 1):

**Windows PowerShell:**

```powershell
cd Streamlit                            # from the project root
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

**macOS / Linux:**

```bash
cd Streamlit                            # from the project root
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

The UI opens at **http://localhost:8501**.

By default the frontend talks to `http://localhost:8000`. If your backend runs
somewhere else, set it before starting:

```bash
BACKEND_URL=http://localhost:8000 streamlit run app.py        # macOS / Linux
set BACKEND_URL=http://localhost:8000 && streamlit run app.py # Windows CMD
$env:BACKEND_URL="http://localhost:8000"; streamlit run app.py # Windows PowerShell
```

## A.4 — Test the whole thing end-to-end (Method A)

1. Open **http://localhost:8501** → **Register** (name, email, password) → you land logged in.
2. **Create a project** (any name, e.g. `demo`).
3. **Connect a repository** — paste a public GitHub URL, e.g.
   `https://github.com/sheikhamir1/HTML-Complete-Course` (or any small repo), branch `main`.
4. Click **Index repository** and watch the progress bar climb to 100% (status: `indexed`).
5. **Files tab** — browse the indexed tree; click a file to view content.
6. **Architecture tab** — see the detected components and dependency edges.
7. **Documents tab** — README/docs found in the repo.
8. **Search tab** — try a query like `login` or `database`.
9. **Chat tab** — create a conversation and ask *"how does authentication work here?"*
10. **Re-index** — click Index again to confirm re-indexing works (old chunks are replaced).

Backend smoke test with curl instead of the UI (optional):

```bash
# register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name":"Demo User","email":"demo@example.com","password":"secret123"}'

# login → copy the access_token from the response
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"demo@example.com","password":"secret123"}' \
  | python -c "import sys,json;print(json.load(sys.stdin)['access_token'])")

# create a project → copy the id
PROJECT_ID=$(curl -s -X POST http://localhost:8000/api/v1/projects/ \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"name":"demo"}' | python -c "import sys,json;print(json.load(sys.stdin)['id'])")

# connect a repo, then index it
curl -X POST http://localhost:8000/api/v1/projects/$PROJECT_ID/repository/connect \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"url":"https://github.com/sheikhamir1/HTML-Complete-Course","branch":"main"}'

curl -X POST http://localhost:8000/api/v1/projects/$PROJECT_ID/repository/index \
  -H "Authorization: Bearer $TOKEN"

# poll progress until {"status":"indexed","progress":100}
curl http://localhost:8000/api/v1/projects/$PROJECT_ID/repository/index-progress \
  -H "Authorization: Bearer $TOKEN"

# search + architecture
curl -X POST "http://localhost:8000/api/v1/projects/$PROJECT_ID/search/?query=html" \
  -H "Authorization: Bearer $TOKEN"
curl http://localhost:8000/api/v1/projects/$PROJECT_ID/architecture/ \
  -H "Authorization: Bearer $TOKEN"
```

## A.5 — Stop everything

```bash
# terminals: Ctrl+C for uvicorn and streamlit, then from the project root:
docker compose down                 # stop Postgres (data is kept)
docker compose down -v && rm -rf "Docker Volume/postgres_data"   # also wipe the DB
```

---

# Method B — Full Docker (all three containers)

One command builds the **backend** and **streamlit** images and starts
**postgres + backend + streamlit**. Postgres is the same container as before.

Create a `.env` at the **project root** with your Gemini key — `docker compose`
substitutes these into the containers (Gemini is the default provider):

```bash
# project root .env
GEMINI_API_KEY=AIza...
JWT_SECRET_KEY=some-long-random-string
```

> In Docker mode the backend reads **only** the root `.env` via compose — the
> `backend/.env` file is deliberately not copied into the image. So a Gemini key
> placed in `backend/.env` has **no effect** when you run `docker compose up`;
> it must go in the project-root `.env`.
> If you already started the stack and the log says
> `OPENAI_API_KEY is not configured`, your provider is still the old default —
> update the files, then recreate the container: `docker compose up -d backend`.

## B.1 — Build and start

From the **project root**:

```bash
docker compose up --build -d
docker compose ps
```

Wait until all three containers show `healthy`/`running`:

- `codebase-investigator-postgres` (port **5433** on your machine)
- `codebase-investigator-backend` (port **8000**)
- `codebase-investigator-streamlit` (port **8501**)

On first start the **backend container automatically runs `alembic upgrade head`**
(it creates the pgvector extension and all tables), then starts Uvicorn.
Follow along with:

```bash
docker compose logs -f backend      # Ctrl+C to stop watching (keeps running)
```

## B.2 — Test the Docker stack

```bash
curl http://localhost:8000/health
# → {"status":"ok"}
```

Then open **http://localhost:8501** and repeat exactly the same end-to-end
flow from step **A.4** (register → project → connect repo → index → files →
architecture → search → chat). Everything behaves identically — the Streamlit
container simply talks to the backend over the internal Docker network
(`BACKEND_URL=http://backend:8000`, already set in compose).

Run the test suite inside the backend container:

```bash
docker compose exec backend python -m pytest tests/unit -q   # fast, DB-free
docker compose exec backend python -m pytest tests -q        # full (134 tests)
```

Run a migration again manually (only needed if you add new migrations later):

```bash
docker compose exec backend alembic upgrade head
```

Rebuild after code changes:

```bash
docker compose up -d --build
```

Stop / wipe:

```bash
docker compose down                              # stop all, data kept
docker compose down -v                           # stop all
rm -rf "Docker Volume/postgres_data"             # wipe the database files
```

Where things live in Docker mode:

- Cloned repositories persist in `./repositories/` on your machine (mounted into the backend container).
- Database files persist in `./Docker Volume/postgres_data/`.

---

- **Backend logs show `embedding attempt ... failed: OPENAI_API_KEY is not configured` (you use Gemini)** — the provider is still OpenAI: in Docker mode the providers are read from the **project-root `.env`** (not `backend/.env`). Current files default both providers to `gemini`; pull the updated `docker-compose.yml`/`config.py`, put `GEMINI_API_KEY=...` in the root `.env`, then `docker compose up -d backend` (re-index afterwards to create embeddings for previously-stored chunks).
- **Backend logs show `GEMINI_API_KEY is not configured`** — key is missing where the backend can see it: root `.env` in Docker mode (recreate with `docker compose up -d backend`), or `backend/.env` in the local method (just restart uvicorn).
- **`(trapped) error reading bcrypt version` warning in the backend log** — harmless passlib/bcrypt version-probe noise; logins work fine (you can see `200 OK` on `/auth/login`).

# What works without API keys

| Feature | Without `GEMINI_API_KEY` | With `GEMINI_API_KEY` |
|---|---|---|
| Register/login, projects, repo connect, **indexing**, files tree, file content, documents, architecture graph | ✅ fully works | ✅ |
| Repository **search**, chat answers | ✅ runs, but reports *"I couldn't find enough evidence…"* (no embeddings can be produced) | ✅ full RAG answers with source citations |

Nothing crashes without keys — embedding/LLM failures are logged and the app degrades gracefully. Gemini embedding uses `gemini-embedding-001` at **1536 dimensions** (matching the pgvector column) and the chat model defaults to `gemini-3.5-flash-lite`; override either via `GEMINI_EMBEDDING_MODEL` / `GEMINI_LLM_MODEL`.

# Troubleshooting

- **`error: Microsoft Visual C++ 14.0 or greater is required` (or a Rust/`link.exe` build) during `pip install -r requirements.txt`** — pip was trying to *compile* `psycopg2-binary` / `tree-sitter` / `pydantic-core` from source because it found **no prebuilt wheel for your Python** (typically Python 3.14 + an old `requirements.txt`). Fixes, easiest first:
  1. Make sure you have **this project's current `requirements.txt`** — it pins per-Python wheel versions for 3.11–3.14 (verified on PyPI + test suite), so `pip install -r requirements.txt` never compiles anything.
  2. Or build the backend venv with **Python 3.12**: `py -3.12 -m venv .venv` (or `conda create -n aci python=3.12 -y`), then re-run `pip install -r requirements.txt`.
  3. Or use **Method B (full Docker)** — no Python installs at all.
- **`source : The term 'source' is not recognized`** — you're on Windows; `source` only exists on macOS/Linux. Use `.venv\Scripts\activate` (PowerShell) or `.venv\Scripts\activate.bat` (CMD).
- **`To modify pip, please run ... python.exe -m pip install --upgrade pip`** — normal on Windows venvs; use `python -m pip install --upgrade pip`.
- **PowerShell says "running scripts is disabled on this system" when activating** — once per machine: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then activate again.

- **`Could not connect to database` / `/health` fails** — Postgres not up or wrong port: `docker compose ps` must show postgres `healthy`, and `DATABASE_URL` must use **5433** (local method) or host `postgres:5432` (full Docker — already set in compose).
- **Port already in use (8000 / 8501 / 5433)** — stop whatever holds it, or change `"8000:8000"` / `"8501:8501"` in `docker-compose.yml` / the uvicorn `--port` flag.
- **`CREATE EXTENSION ... permission denied`** — only if you point at your own external Postgres where the user isn't a superuser. The provided `pgvector/pgvector` Docker image handles this automatically; don't change `POSTGRES_USER`.
- **Old broken database?** — If you ever ran the *old* initial migration (the one with the wrong `embedding` column type), wipe once and start clean:
  `docker compose down && rm -rf "Docker Volume/postgres_data" && docker compose up -d postgres` → then `alembic upgrade head` (Method A) or `docker compose up --build -d` (Method B).
- **Search/chat returns `429`** — the rate limiter allows **10 AI requests per minute per endpoint**; wait ~60s (this is intentional, not a bug).
- **Windows** — use `.venv\Scripts\activate` and the CMD/PowerShell env-var syntax shown in A.3; all other commands are identical.
- **Slow first `docker compose up --build`** — the backend image installs ~20 Python packages (tree-sitter, SQLAlchemy, etc.); subsequent builds are cached.
