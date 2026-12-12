# TractorHub

**One Platform. Everything About Tractors.**

A full-stack tractor and agricultural marketplace platform for India, supporting English and Telugu.

## Tech Stack
- **Frontend:** HTML5, CSS3, Vanilla JavaScript (ES Modules)
- **Backend:** Python 3.13, FastAPI, Pydantic
- **Database & Services:** Supabase PostgreSQL, Supabase Auth, Supabase Storage, Supabase Realtime

## Setup Instructions

### 1. Environment Variables
Copy `.env.example` to `.env` and fill in your Supabase credentials:
- `SUPABASE_URL`
- `SUPABASE_ANON_KEY`
- `SUPABASE_SERVICE_ROLE_KEY`

For the frontend, set `window.TRACTORHUB_SUPABASE_URL` and `window.TRACTORHUB_SUPABASE_ANON_KEY` in `frontend/js/core/config.js` (never place `SUPABASE_SERVICE_ROLE_KEY` in frontend files).

### 2. Database Migrations
Run the SQL files in `supabase/migrations/` in order in your Supabase SQL Editor:
1. `001_initial_schema.sql`
2. `002_rls_policies.sql`
3. `003_storage_buckets.sql`
4. `004_seed_data.sql`

### 3. Run Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
Swagger API docs will be available at `http://localhost:8000/docs`.

### 4. Run Frontend
Serve the repository root with any static server (e.g., `python -m http.server 5500`) and open `http://localhost:5500/frontend/index.html`.

### 5. Run Tests
```bash
cd backend
pytest -v
```
