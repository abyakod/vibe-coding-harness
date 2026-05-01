# Vibe Coding Harness — Project Context

> Load this at the start of every AI session for this repo.
> Keep under 200 lines. Every line competes for the model's attention budget.

## Stack

Python 3.11 · stdlib only · SQLite (sqlite3, WAL mode) · No external dependencies

## What This Repo Is

Reference implementation of the "Vibe Coding is 10% Prompting, 90% Harness Engineering" BKM framework.
Two parallel builds of a URL shortener:
- `demo_app/chaos/` — naive vibe coding, 7 production bugs
- `demo_app/engineered/` — spec-first + harness-first, 0 bugs, 27 tests

## Key Invariants (never violate)

- **No f-string SQL** — parameterized queries only in all Python files
- **No bare `except`** — catch specific exception types
- **No external dependencies** — stdlib only for demo_app/ (anthropic SDK is optional, for llm_judge.py only)
- **Harness first** — test_harness.py must be written/updated before app.py changes
- **Immutable data objects** — ShortLink is a frozen dataclass; do not change this

## Current State

- `demo_app/engineered/test_harness.py` — 27 tests, all passing
- `demo_app/engineered/app.py` — production-grade URLShortener with SQLite persistence
- `demo_app/llm_judge.py` — LLM-as-Judge script (requires ANTHROPIC_API_KEY)
- `demo_app/web/` — interactive dashboard (open index.html directly)

## Files: What to Touch

| File | Purpose | Rule |
|------|---------|------|
| `demo_app/engineered/app.py` | Reference implementation | Only modify after updating test_harness.py |
| `demo_app/engineered/test_harness.py` | 4-layer harness | Human writes this — never let AI write its own tests |
| `demo_app/engineered/context_spec.md` | Spec for the engineered build | Do not modify unless feature scope changes |
| `skills/*.md` | BKM skill files | Dense, scannable, written for LLM to load |
| `docs/technical-debt.md` | Tech debt log | Add entries here, never inline TODO comments |

## Files: Do NOT Touch

- `demo_app/chaos/app.py` — intentionally buggy; do not fix it
- `demo_app/engineered/context_spec.md` — frozen; it was written before app.py

## Non-obvious Commands

```bash
# Run the harness
python3 demo_app/engineered/test_harness.py

# Run LLM-as-Judge (requires ANTHROPIC_API_KEY)
python3 demo_app/llm_judge.py

# Open dashboard
open demo_app/web/index.html
```

## Known Tech Debt (do not extend)

See `docs/technical-debt.md` for the full list.

## Session Hygiene

1. State today's goal in one sentence before any code changes
2. Scope your session: one concern, one testable deliverable
3. After any accepted architectural decision → update this file
4. After any session → update `docs/technical-debt.md` with new TODOs
