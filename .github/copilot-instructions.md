# GitHub Copilot Repository Instructions
# Applies repo-wide to all files.
# Keep this architectural — not task-specific.

## Project Purpose
Reference implementation of spec-first, harness-first AI-assisted development.
Two parallel builds: chaos (naive vibe coding) vs engineered (BKM-applied).

## Architecture Invariants
- Python 3.11+, stdlib only — no external dependencies for demo_app/
- SQLite via sqlite3 with WAL mode — no ORM
- Data objects are frozen dataclasses (immutable)
- All DB access is parameterized — never f-string SQL
- All public methods have type hints and docstrings

## Critical Boundaries
- `demo_app/chaos/app.py` is intentionally buggy — do not fix it
- `demo_app/engineered/test_harness.py` is written by humans — do not auto-generate it
- `demo_app/engineered/context_spec.md` is the source of truth — do not modify it

## Code Standards
- No bare `except:` — catch specific exception types
- No swallowed exceptions — all error paths must propagate or log
- No hardcoded test data in app.py — test data belongs in test_harness.py
- No print() statements in app.py — use proper logging if needed

## PR Requirement
Every PR touching demo_app/engineered/ must include:
- Harness test count (X/27 passing)
- LLM-as-Judge verdict
- Plain English description of what changed
