"""Settings read from environment variables, so the same code runs locally and on Vercel."""

import os

# The frontend's dev server; always allowed so local development keeps working.
LOCAL_FRONTEND = "http://localhost:5173"


def database_url(*names: str) -> str:
    """Return the first database URL that is set, in the form SQLAlchemy expects.

    Neon on Vercel sets DATABASE_URL. Fails loudly instead of
    starting with no database.
    """
    value = next((os.getenv(name) for name in names if os.getenv(name)), None)
    if not value:
        raise RuntimeError(
            f"No database configured: set {' or '.join(names)} to a Postgres connection string "
            "(on Vercel, connect a Neon database to this project)."
        )
    # SQLAlchemy only accepts the postgresql:// scheme, but many hosts hand out postgres://.
    if value.startswith("postgres://"):
        value = "postgresql://" + value[len("postgres://") :]
    return value


def allowed_origins() -> list[str]:
    """Origins allowed to call the API: FRONTEND_ORIGIN (comma-separated) plus local dev."""
    configured = [o.strip().rstrip("/") for o in os.getenv("FRONTEND_ORIGIN", "").split(",")]
    return [o for o in configured if o] + [LOCAL_FRONTEND]
