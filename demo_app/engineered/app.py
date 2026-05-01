"""
Engineered URL Shortener — Spec-Driven Vibe Coding Reference.

Built in sequence:
  1. context_spec.md written first (spec-driven development)
  2. test_harness.py written from spec BEFORE this file (harness-first)
  3. Context pack loaded at session start (context engineering)
  4. Structured prompts only (prompt discipline)
  5. LLM-as-Judge review on completion (judge framework)

Build this 3 times with spec + skills loaded → same correct result every time.
Compare with chaos/app.py — same feature, different bugs every run.
"""

import re
import sqlite3
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional

# ── Data Model ──────────────────────────────────────────────────────────────

_URL_RE = re.compile(r"^https?://\S+$")
_BASE62 = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"


@dataclass(frozen=True)  # Immutable — callers cannot corrupt internal state
class ShortLink:
    """A shortened URL entry. Immutable after creation."""
    id:         str
    code:       str
    url:        str
    clicks:     int
    created_at: datetime
    updated_at: datetime


def _generate_code() -> str:
    """Generate a 6-char base62 code from uuid4. Non-sequential, non-predictable."""
    num = uuid.uuid4().int
    chars = []
    for _ in range(6):
        num, remainder = divmod(num, 62)
        chars.append(_BASE62[remainder])
    return "".join(chars)


# ── Manager ─────────────────────────────────────────────────────────────────

class URLShortener:
    """
    Production-ready URL shortener backed by SQLite.

    All data survives process restarts. UNIQUE constraints on both `code`
    and `url` columns prevent duplicates at the database layer. Click
    counting is atomic — no lost increments under concurrent load.

    Usage:
        s = URLShortener()               # persists to shortener.db
        s = URLShortener(":memory:")      # in-memory (for tests)
    """

    def __init__(self, db_path: str = "shortener.db") -> None:
        """Connect to SQLite, enable WAL mode, create schema if needed."""
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._init_schema()

    def _init_schema(self) -> None:
        self._conn.execute("""
            CREATE TABLE IF NOT EXISTS links (
                id         TEXT PRIMARY KEY,
                code       TEXT NOT NULL UNIQUE,
                url        TEXT NOT NULL UNIQUE,
                clicks     INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        self._conn.commit()

    # ── Validation ──────────────────────────────────────────────────────────

    @staticmethod
    def _validate_url(url: str) -> str:
        """Strip and validate URL. Raises ValueError for invalid input."""
        url = url.strip()
        if not url:
            raise ValueError("URL cannot be empty")
        if len(url) > 2048:
            raise ValueError("URL too long — maximum 2048 characters")
        if not _URL_RE.match(url):
            raise ValueError(
                f"Invalid URL format: must start with http:// or https://"
            )
        return url

    # ── Core Operations ─────────────────────────────────────────────────────

    def shorten(self, url: str) -> ShortLink:
        """
        Shorten a URL, or return the existing entry if already shortened.

        Idempotent: calling shorten() with the same URL always returns the
        same ShortLink with the same code.

        Args:
            url: The full URL to shorten.

        Returns:
            ShortLink with a unique 6-char code.

        Raises:
            ValueError: If URL is empty, too long, or has invalid format.
        """
        url = self._validate_url(url)

        # Check for existing entry first (idempotent)
        existing = self.get_by_url(url)
        if existing:
            return existing

        now = datetime.now(timezone.utc).isoformat()
        link_id = str(uuid.uuid4())

        # Generate code with collision retry
        for _ in range(10):
            code = _generate_code()
            try:
                self._conn.execute("""
                    INSERT INTO links (id, code, url, clicks, created_at, updated_at)
                    VALUES (?, ?, ?, 0, ?, ?)
                """, (link_id, code, url, now, now))
                self._conn.commit()
                return self._get_by_id(link_id)
            except sqlite3.IntegrityError:
                continue  # Code collision — retry with new code

        raise RuntimeError("Failed to generate unique code after 10 attempts")

    def resolve(self, code: str) -> Optional[str]:
        """
        Look up a short code, increment clicks atomically, return the URL.

        Args:
            code: The 6-char short code.

        Returns:
            The original URL string, or None if code not found.
        """
        # Atomic click increment + fetch in one transaction
        self._conn.execute(
            "UPDATE links SET clicks = clicks + 1, updated_at = ? WHERE code = ?",
            (datetime.now(timezone.utc).isoformat(), code)
        )
        self._conn.commit()

        row = self._conn.execute(
            "SELECT url FROM links WHERE code = ?", (code,)
        ).fetchone()
        return row["url"] if row else None

    def stats(self, code: str) -> Optional[ShortLink]:
        """
        Return stats for a short code without incrementing clicks.

        Returns:
            ShortLink if found, None otherwise.
        """
        row = self._conn.execute(
            "SELECT * FROM links WHERE code = ?", (code,)
        ).fetchone()
        return self._row_to_link(row) if row else None

    def get_by_url(self, url: str) -> Optional[ShortLink]:
        """Look up a ShortLink by its original URL."""
        url = url.strip()
        row = self._conn.execute(
            "SELECT * FROM links WHERE url = ?", (url,)
        ).fetchone()
        return self._row_to_link(row) if row else None

    def list_all(self) -> list[ShortLink]:
        """Return all shortened links, ordered by creation time descending."""
        rows = self._conn.execute(
            "SELECT * FROM links ORDER BY created_at DESC"
        ).fetchall()
        return [self._row_to_link(r) for r in rows]

    # ── Internals ────────────────────────────────────────────────────────────

    def _get_by_id(self, link_id: str) -> ShortLink:
        row = self._conn.execute(
            "SELECT * FROM links WHERE id = ?", (link_id,)
        ).fetchone()
        if not row:
            raise ValueError(f"Link '{link_id}' not found")
        return self._row_to_link(row)

    @staticmethod
    def _row_to_link(row: sqlite3.Row) -> ShortLink:
        return ShortLink(
            id=row["id"],
            code=row["code"],
            url=row["url"],
            clicks=row["clicks"],
            created_at=datetime.fromisoformat(row["created_at"]),
            updated_at=datetime.fromisoformat(row["updated_at"]),
        )

    def __del__(self):
        if hasattr(self, "_conn"):
            self._conn.close()
