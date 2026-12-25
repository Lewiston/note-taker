"""Daily limits on write requests.

Counts live in the database, not in memory, because each request on Vercel can land on a
different server instance. A visitor is identified by a salted hash of their IP address, so
raw IPs are never stored. Counts reset at midnight UTC.
"""

import hashlib
import os
from datetime import datetime, time, timedelta, timezone
from functools import wraps

from flask import jsonify, request
from sqlalchemy.dialects import postgresql, sqlite

PER_VISITOR = int(os.getenv("RATE_LIMIT_PER_DAY", "10"))


def _today():
    return datetime.now(timezone.utc).date()


def _seconds_until_midnight() -> int:
    now = datetime.now(timezone.utc)
    midnight = datetime.combine(now.date() + timedelta(days=1), time.min, tzinfo=timezone.utc)
    return int((midnight - now).total_seconds()) + 1


def visitor_key() -> str:
    """A salted SHA-256 of the caller's IP. Vercel sets X-Real-IP / X-Forwarded-For itself."""
    forwarded = request.headers.get("X-Forwarded-For", "").split(",")[0].strip()
    ip = request.headers.get("X-Real-IP") or forwarded or request.remote_addr or "unknown"
    salt = os.getenv("RATE_LIMIT_SALT", "")
    return hashlib.sha256(f"{salt}:{ip}".encode()).hexdigest()


def too_many(message: str):
    """A 429 response that tells the client when to try again."""
    response = jsonify({"error": message})
    response.status_code = 429
    response.headers["Retry-After"] = str(_seconds_until_midnight())
    return response


class RateLimiter:
    def __init__(self, db):
        self.db = db

        class RateLimit(db.Model):
            __tablename__ = "rate_limits"
            key = db.Column(db.String(64), primary_key=True)
            day = db.Column(db.Date, primary_key=True)
            count = db.Column(db.Integer, nullable=False, default=0)

        self.table = RateLimit.__table__

    def hit(self, key: str) -> int:
        """Add one to today's count for `key` and return the new count, in one atomic statement."""
        dialect = self.db.engine.dialect.name
        insert = postgresql.insert if dialect == "postgresql" else sqlite.insert
        statement = (
            insert(self.table)
            .values(key=key, day=_today(), count=1)
            .on_conflict_do_update(
                index_elements=["key", "day"], set_={"count": self.table.c.count + 1}
            )
            .returning(self.table.c.count)
        )
        count = self.db.session.execute(statement).scalar_one()
        # Old days are never read again; drop them so the table stays tiny.
        self.db.session.execute(
            self.table.delete().where(self.table.c.day < _today() - timedelta(days=2))
        )
        self.db.session.commit()
        return count

    def limit_writes(self, view):
        """Decorator: at most PER_VISITOR calls a day per visitor, across all limited routes."""

        @wraps(view)
        def wrapper(*args, **kwargs):
            if self.hit(visitor_key()) > PER_VISITOR:
                return too_many(f"Daily limit reached ({PER_VISITOR} a day). Try again tomorrow.")
            return view(*args, **kwargs)

        return wrapper
