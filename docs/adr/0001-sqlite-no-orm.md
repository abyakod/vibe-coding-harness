# ADR-0001: SQLite over PostgreSQL, No ORM

**Date:** 2026-04-26  
**Status:** Accepted  
**Author:** Amarnath Byakod

---

## Context

The reference implementation needs a persistence layer. Two choices were considered:
1. **PostgreSQL + SQLAlchemy** — production-grade, but requires infra setup (Docker, DB server) before a reader can run the demo
2. **SQLite + stdlib sqlite3** — zero-config, file-based, runs immediately with `python3 demo_app/engineered/test_harness.py`

An ORM (SQLAlchemy) was also considered vs raw sqlite3.

---

## Decision

**Use SQLite via stdlib `sqlite3`, WAL mode. No ORM.**

---

## Rationale

**Why SQLite:**
- Zero dependencies — any Python 3.11+ install can run the demo without setup
- WAL mode handles the concurrent write requirements in the acceptance tests
- The BKM framework is the point, not the database technology — SQLite removes friction from learning it
- The harness tests concurrent access with 20 threads; SQLite WAL handles this correctly

**Why no ORM:**
- Direct SQL makes parameterized queries visible and explicit — key for teaching the "no f-string SQL" invariant
- SQLAlchemy would obscure where and how queries are built, undermining the security lesson
- Keeping it raw sqlite3 means every SQL statement is human-readable in the code

---

## Consequences

**Positive:**
- Zero setup — clone and run
- All SQL is explicit and auditable
- `sqlite3` module is in stdlib — no `pip install` needed

**Negative:**
- Not what a production system at scale would use
- Some PostgreSQL-specific features (e.g., LISTEN/NOTIFY, advanced indexes) are unavailable
- Readers migrating to PostgreSQL will need to adapt the connection/cursor patterns

**Mitigations:**
- `context_spec.md` documents this as an explicit decision
- The skill files (`harness_engineering.md`, `context_engineering.md`) note this is illustrative — the patterns apply to any DB layer
