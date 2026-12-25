# Note Taker App (Full-Stack)

A note-taking app: a React (Vite) frontend in `note-taker/` and a Flask + Postgres API in `backend/`.

## Run locally

Backend:

```bash
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL=postgresql://user:password@localhost/notes   # any Postgres database
python app.py   # http://localhost:5000
```

Frontend:

```bash
cd note-taker
npm install
echo "VITE_API_URL=http://localhost:5000" > .env
npm run dev   # http://localhost:5173
```

Backend tests: `pip install pytest`, then `pytest` in `backend/` (uses a temporary SQLite file).

## API

All routes are in `backend/noteTakerDB.py` (`backend/app.py` just imports the app for Vercel).

- `GET /notes` (optional `?title=` search), `GET /notes/<id>`
- `POST /notes` with `{ "title", "desc", "time" }`, `PUT /notes/<id>`, `DELETE /notes/<id>`

Writes are limited to 10 per visitor per day. Over the limit the API returns `429` with `{ "error": "..." }` and a
`Retry-After` header (seconds until midnight UTC). Counts live in the `rate_limits` table, keyed by a salted hash of
the visitor's IP.

## Environment variables

Backend: `DATABASE_URL` (set automatically when a Neon database is connected on Vercel), `FRONTEND_ORIGIN` (the
frontend's URL, allowed by CORS; `http://localhost:5173` is always allowed), `RATE_LIMIT_SALT` (any random string),
optional `RATE_LIMIT_PER_DAY` (default 10).

Frontend: `VITE_API_URL`, the backend's URL.

## Deploy on Vercel

Two Vercel projects from this repo:

- **Backend**: root directory `backend`, framework Flask. Connect a Neon database (Storage → Neon) and add
  `FRONTEND_ORIGIN` and `RATE_LIMIT_SALT`. Tables are created on start-up.
- **Frontend**: root directory `note-taker`, framework Vite, with `VITE_API_URL` set to the backend's URL.

Pushing to `main` deploys both.
