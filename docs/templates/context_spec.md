# Context Spec Template

> Copy this file to your project root as `context_spec.md`.
> Complete every section before opening any AI tool.
> If you can't fill a section, you're not ready to build.

---

# Context Spec: [Feature Name] v[N]

**Date:** [YYYY-MM-DD]  
**Author:** [Your name]  
**Sprint:** [Sprint N / Q[N] 202X]

---

## What Are We Building?

[1-3 sentences. Be specific. What does it do? Who uses it? What data does it touch?]

Example:
> Single-user task manager with SQLite persistence. CRUD on tasks.
> Data must survive process restarts.

---

## Who Uses This?

- **[User type]**: [what they do with it]
- **[User type]**: [what they do with it]

---

## What Does Success Look Like?

Write these as testable statements — each one becomes a Layer 4 acceptance test.

- [Action] → [observable outcome]
- [Action] → [observable outcome]
- [Performance target]: [specific metric, e.g., "list 100 tasks in < 50ms"]

Example:
> - Create a task → appears in list AND persists after restart
> - Complete a task → excluded from default list
> - Empty title → raises ValueError with clear message
> - 100 tasks → list_tasks() completes in < 50ms

---

## System Constraints

- [Language/runtime version]
- [Database and access pattern]
- [Dependency policy]
- [Type/documentation requirements]

Example:
> - Python 3.11+, stdlib only (no new dependencies)
> - SQLite via sqlite3 — no ORM
> - Type hints and docstrings on all public methods

---

## Data Model

```
[EntityName]:
  [field]:   [type]  — [description]
  [field]:   [type]  — [description]
```

---

## What Is OUT of Scope

- [Feature] ([version it belongs to])
- [Feature] ([why excluded])

Keep this section. It prevents scope creep mid-session.

---

## Edge Cases (minimum 5)

Each edge case becomes a Layer 2 harness test. Write at least 5.

1. [Input condition] → [expected behavior]
2. [Input condition] → [expected behavior]
3. [Input condition] → [expected behavior]
4. [Input condition] → [expected behavior]
5. [Input condition] → [expected behavior]

---

## Definition of Done

Tick these off as you build. Each item must be checked before opening a PR.

- [ ] [Acceptance criterion from "What Does Success Look Like"]
- [ ] [Acceptance criterion from "What Does Success Look Like"]
- [ ] All 4 harness layers pass (test_harness.py exits 0)
- [ ] LLM-as-Judge returns SHIP or SHIP WITH MINOR FIXES
- [ ] CRITICAL issues from LLM judge resolved

---

*Generated from: `docs/templates/context_spec.md`*
*Framework: [github.com/abyakod/vibe-coding-harness](https://github.com/abyakod/vibe-coding-harness)*
