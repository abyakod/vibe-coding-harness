# Technical Debt Log

> AI sessions log TODOs here — not inline comments.
> Reviewed and triaged each sprint.
> Format: `[Date] [File] [Issue] [Priority] [Assigned]`

---

## Open Items

| Date | File | Issue | Priority | Status |
|------|------|-------|----------|--------|
| 2026-04-26 | `demo_app/llm_judge.py` | `__del__` for DB cleanup in URLShortener is unreliable in CPython — use context manager | Low | Open |
| 2026-04-26 | `demo_app/web/app.js` | Harness simulation is client-side only — consider server-sent events for live run | Low | Deferred to v2 |
| 2026-04-26 | `skills/harness_engineering.md` | Add async harness pattern (aiohttp, asyncio) for teams using FastAPI | Medium | Open |

---

## Resolved Items

| Date Resolved | File | Issue | Resolution |
|---------------|------|-------|------------|
| — | — | — | — |

---

## Conventions

- **High**: blocks a release or creates a known data-loss risk
- **Medium**: should be addressed this sprint
- **Low**: address when touching the file for another reason
- **Deferred**: explicitly scoped out of current version, documented in `context_spec.md`

Never add TODO comments inline to `app.py` or skill files — log them here instead.
