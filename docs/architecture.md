# Vibe Coding Harness — Architecture

## System Overview

This repository implements a **spec-first, harness-first** BKM framework for AI-assisted development. It demonstrates the discipline through a concrete reference implementation — a URL shortener built two ways.

## Components

### 1. The Skill System (`skills/`)

Five skill files that encode institutional knowledge as loadable AI context:

```
SKILL.md               ← manifest; "Load SKILL.md" activates all 5 skills
skills/
  product_planning.md  ← BKM #1: spec template, edge case discipline
  context_engineering.md ← BKM #2: context file + context pack pattern
  harness_engineering.md ← BKM #3: 4-layer harness model
  prompt_patterns.md   ← BKM #4: [ROLE][CONTEXT][TASK][CONSTRAINTS] template
  llm_judge.md         ← BKM #5: LLM-as-Judge + Human-as-Judge gate
```

Each skill file is **compiled context** — dense, scannable, written for LLM to consume. A human engineer reads skills once; an AI session loads them fresh every time.

### 2. The Reference Implementation (`demo_app/`)

Two parallel builds of the same URL shortener feature:

| Build | Code | Tests | Bugs |
|-------|------|-------|------|
| `chaos/` | 50 lines, 1 freehand prompt | None | 7 production bugs |
| `engineered/` | 170 lines, spec-first | 27 tests, 4 layers | 0 |

### 3. The LLM-as-Judge (`demo_app/llm_judge.py`)

Semantic review script that runs after the harness passes. Uses Claude to find issues automated tests miss: SQL injection, race conditions, API misuse patterns.

### 4. The Interactive Dashboard (`demo_app/web/`)

Single-page web app showing side-by-side code comparison, live harness simulation, and the pre-ship BKM checklist.

### 5. The Context Files

Multiple tool-specific context files showing the same discipline across tools:

| File | Tool |
|------|------|
| `CLAUDE.md` | Claude Code (loads every session) |
| `.cursor/rules/harness.mdc` | Cursor (per file pattern) |
| `.github/copilot-instructions.md` | GitHub Copilot (repo-wide) |
| `.windsurf/rules` | Windsurf (committed to git, team-shared) |

## The 4-Layer Harness

```
Layer 4: Acceptance Tests  ← spec success metrics — does it fulfill context_spec.md?
Layer 3: Contract Tests    ← API shape, data model, return types
Layer 2: Edge Case Tests   ← every documented edge case, no exceptions
Layer 1: Smoke Tests       ← does it import? does it instantiate?
         ─────────────────────────────────────────────────────────
         Run bottom-up. Fail fast. Fail loudly.
```

**Rule:** The harness is written before the feature. It is the definition of done.

## Key Design Decisions

See `docs/adr/` for Architecture Decision Records.

- **ADR-0001**: SQLite over PostgreSQL for stdlib-only demo
- No ORM — direct sqlite3 for explicit SQL visibility
- Frozen dataclasses for all data objects (immutability by default)
- WAL mode for concurrent access without external locks
