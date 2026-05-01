# Context Spec: URL Shortener (VibeSafe Engineered Build)
# Generated from: skills/product_planning.md template
# Date: 2026-04-26

## What Are We Building?

A production-ready URL shortener. Users submit a long URL and receive a short
code. Resolving the code returns the original URL and increments a click counter.
All data persists across restarts.

This is the BKM-applied reference implementation. Compare with `../chaos/app.py`.

## Who Uses This?

- **End users**: submit URLs to shorten, share short links
- **App owners**: view click statistics per link
- Single deployment (no auth in v1)

## What Does Success Look Like?

- `shorten("https://example.com/long")` → returns an entry with a unique code
- `resolve(code)` → returns the URL and increments click count atomically
- Same URL shortened twice → returns same entry (idempotent, no duplicate)
- `shorten("")` → raises ValueError
- `shorten("not-a-url")` → raises ValueError
- `stats(code)` → returns immutable entry with click count
- All data survives process restarts
- Build this 3 times with spec+skills → identical correct result every time

## System Constraints

- Python 3.11+, stdlib only — no external dependencies
- SQLite via stdlib `sqlite3`, WAL mode
- UNIQUE constraint on both `code` and `url` columns
- Collision-resistant code generation (base62 from uuid4, not hash truncation)
- Type hints and docstrings on all public methods
- No f-string SQL — parameterized queries only

## Data Model

```
ShortLink:
  id:          str (uuid4)              — primary key
  code:        str (6 chars, base62)    — unique, URL-safe, non-sequential
  url:         str                       — unique, validated format
  clicks:      int                       — incremented atomically on resolve
  created_at:  datetime (UTC)
  updated_at:  datetime (UTC)
```

## What Is OUT of Scope

- Custom vanity codes (v2)
- Link expiry / TTL (v2)
- Rate limiting (separate middleware)
- Authentication
- Redirect service (this returns data; a web layer redirects)

## Edge Cases (8 documented)

1. Empty URL → ValueError: "URL cannot be empty"
2. Invalid URL format (no scheme) → ValueError: must start with http:// or https://
3. Extremely long URL (>2048 chars) → ValueError: "URL too long"
4. Duplicate URL shortened → idempotent: return existing entry unchanged
5. resolve() unknown code → returns None (not an error)
6. stats() unknown code → returns None
7. Concurrent resolve() calls → click count is correct (no lost increments)
8. Code generation collisions → retry with new uuid (not hash-based)

## Definition of Done

- [ ] shorten() validates URL format and length
- [ ] shorten() is idempotent on duplicate URLs
- [ ] Codes are non-sequential, non-predictable (base62 from uuid)
- [ ] resolve() increments clicks atomically
- [ ] All data persists across restarts
- [ ] stats() returns immutable dataclass
- [ ] All 4 harness layers pass (test_harness.py exits 0)
- [ ] LLM-as-Judge returns SHIP or SHIP WITH MINOR FIXES
