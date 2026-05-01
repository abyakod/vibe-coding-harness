# Vibe Coding is 10% Prompting, 90% Harness Engineering

> *A complete reference implementation of the BKM framework for production-grade AI-assisted development.*
>
> Companion repo for the [Medium article](https://medium.com/@abyakod/vibe-coding-is-10-prompting-90-skills-spec-harness-engineering-a04c34296d0f) by [Amarnath Byakod](https://medium.com/@abyakod).

---

## The Problem

You ask an AI to build a feature → it writes convincing code in 4 seconds → it compiles → you ship it → it's 2:47am and production is down.

Not because the AI wrote bad code. Because **you didn't give it a spec, a harness, or a context file.** It improvised — brilliantly, plausibly, wrongly.

## The Fix

```
Spec First → Harness First → Structured Prompt → Validate → Ship
```

The prompt is the last 10% of the job. This repo is the other 90%.

---

## Quick Start

```bash
git clone https://github.com/abyakod/vibe-coding-harness
cd vibe-coding-harness

# See what naive vibe coding produces (7 production bugs)
cat demo_app/chaos/app.py

# Run the spec-driven harness (27/27 should pass)
python3 demo_app/engineered/test_harness.py

# Run LLM-as-Judge (requires Anthropic API key)
export ANTHROPIC_API_KEY=sk-ant-...
python3 demo_app/llm_judge.py

# Open the interactive comparison dashboard
open demo_app/web/index.html
```

---

## What's in Here

```
vibe-coding-harness/
│
├── CLAUDE.md                          ← Load every session (keep under 200 lines)
├── CLAUDE.local.md                    ← Personal overrides — gitignored
├── SKILL.md                           ← Skill manifest — "Load SKILL.md" = institutional memory
│
├── skills/                            ← REUSABLE KNOWLEDGE MODULES
│   ├── product_planning.md            ← BKM #1: Spec template + edge case discipline
│   ├── context_engineering.md         ← BKM #2: Context file + session context pack
│   ├── harness_engineering.md         ← BKM #3: 4-layer harness model
│   ├── prompt_patterns.md             ← BKM #4: Structured prompts + judge framework
│   └── llm_judge.md                   ← BKM #5: LLM-as-Judge + Human-as-Judge
│
├── demo_app/
│   ├── chaos/                         ← Naive vibe coding: 1 freehand prompt, 7 bugs
│   │   ├── app.py
│   │   └── README.md                  ← Documents all 7 bugs with severity
│   ├── engineered/                    ← Same feature, every BKM applied: 0 bugs, 27 tests
│   │   ├── context_spec.md            ← Written first, before any prompt
│   │   ├── app.py                     ← 170 lines, type-safe, persisted, documented
│   │   └── test_harness.py            ← 27 tests across 4 layers, written before the code
│   ├── llm_judge.py                   ← LLM-as-Judge semantic review script
│   └── web/                           ← Interactive side-by-side comparison dashboard
│       ├── index.html
│       ├── style.css
│       └── app.js
│
├── docs/
│   ├── architecture.md                ← Harness system architecture
│   ├── technical-debt.md              ← AI logs TODOs here — reviewed each sprint
│   ├── adr/                           ← Architecture Decision Records
│   │   └── 0001-sqlite-no-orm.md
│   ├── templates/
│   │   ├── context_spec.md            ← Template for your own context_spec.md
│   │   └── structured_prompt.md       ← Template for your own structured prompts
│   └── diagrams/
│       └── README.md                  ← 5 diagrams from the article (described here)
│
├── .cursor/rules/
│   └── harness.mdc                    ← Cursor rules (replaces .cursorrules)
├── .github/
│   └── copilot-instructions.md        ← GitHub Copilot repo-wide instructions
└── .windsurf/
    └── rules                          ← Windsurf Cascade rules (committed to git)
```

---

## The 5 BKMs at a Glance

| # | BKM | What it prevents | Artifact |
|---|-----|-----------------|---------|
| 1 | **Product Planning First** | Building the wrong thing at 10× speed | `context_spec.md` |
| 2 | **Context Engineering** | Context drift, contradictory sessions | `CLAUDE.md` + session context pack |
| 3 | **Harness Engineering** | Unvalidated AI output shipping to production | `test_harness.py` (written first) |
| 4 | **Structured Prompt Pattern** | 7 bugs from 1 freehand prompt | `[ROLE][CONTEXT][TASK][CONSTRAINTS]` |
| 5 | **LLM-as-Judge + Human Gate** | Semantic issues tests can't reach | `llm_judge.py` + PR gate template |

---

## Tool Support

The harness works with any AI coding tool. The context file name differs — the discipline is identical.

| Tool | Context file | Context window | Pattern |
|------|-------------|----------------|---------|
| **Cursor** | `.cursor/rules/*.mdc` | ~32K (agent) | See `.cursor/rules/harness.mdc` |
| **Claude Code** | `CLAUDE.md` | 200K tokens | See `CLAUDE.md` |
| **Windsurf** | `.windsurf/rules` | ~32K (Cascade) | See `.windsurf/rules` |
| **GitHub Copilot** | `.github/copilot-instructions.md` | Single-file focus | See `.github/copilot-instructions.md` |
| **Google Antigravity** | Knowledge base | 2M (Gemini 3.1) | Paste skill files into knowledge base |

**One rule across all tools:** keep the context file under 200 lines. A 2026 ETH Zurich study found frontier models reliably follow ~150–200 instructions before instruction-following degrades uniformly.

---

## The Demo: Chaos vs Engineered

The reference implementation is a **URL shortener** — simple enough to understand in 60 seconds, complex enough to contain real production failure modes.

**`demo_app/chaos/app.py`** — 50 lines, 1 freehand prompt, 7 production bugs:

| Severity | Bug | Consequence |
|----------|-----|-------------|
| 🔴 Critical | No persistence | All links die on restart |
| 🔴 Critical | Click counter not atomic | Analytics are fiction under load |
| 🟠 High | No URL validation | `shorten("")` succeeds silently |
| 🟠 High | Hash collisions overwrite | First URL's links silently break |
| 🟠 High | Predictable codes | Attackers enumerate all URLs |
| 🟡 Medium | No input sanitization | Stored XSS via malicious URLs |
| 🟡 Medium | Mutable return values | Callers corrupt internal state |

**`demo_app/engineered/app.py`** — Same feature, every BKM applied:
- Written after `context_spec.md` was finalised
- Type-safe, persisted (SQLite WAL), fully documented
- 0 production bugs
- 27 tests across 4 harness layers — all passing

```
═════════════════════════════════════════════════════════════════
  VIBESAFE HARNESS — engineered/app.py (URLShortener)
  Written from: context_spec.md (before code was written)
═════════════════════════════════════════════════════════════════

Layer 1: Smoke Tests
  ✓ [SMOKE   ] module imports without error
  ✓ [SMOKE   ] URLShortener() initializes
  ✓ [SMOKE   ] list_all() on empty DB returns []

Layer 2: Edge Case Tests  (from context_spec.md)
  ✓ [EDGE    ] empty URL → ValueError
  ✓ [EDGE    ] duplicate URL shorten is idempotent — same code returned
  ... 5 more edge case tests ...

Layer 3: Contract Tests  (data model from context_spec.md)
  ✓ [CONTRACT] shorten() returns a ShortLink
  ✓ [CONTRACT] ShortLink is immutable (frozen dataclass)
  ✓ [CONTRACT] code is 6 characters
  ... 4 more contract tests ...

Layer 4: Acceptance Tests  (Definition of Done)
  ✓ [ACCEPT  ] links persist across URLShortener restarts
  ✓ [ACCEPT  ] resolve() increments click count
  ✓ [ACCEPT  ] 20 concurrent resolves → clicks = 20 (atomic)
  ... 5 more acceptance tests ...

─────────────────────────────────────────────────────────────────
  Result: 27/27 tests passed

  ✅  ALL TESTS PASSED — CLEARED FOR LLM JUDGE REVIEW
```

---

## The SKILL.md System

At the start of any session, one line: **"Load SKILL.md."**

The AI inherits the institutional memory of every decision your team has made. A new engineer inherits it on day one. A new session inherits it in two seconds.

```yaml
# SKILL.md
name: vibe-coding-bkm
skills:
  - skills/product_planning.md
  - skills/context_engineering.md
  - skills/harness_engineering.md
  - skills/prompt_patterns.md
  - skills/llm_judge.md
```

Skills compound. Every pattern you encode is one fewer decision the AI improvises.

---

## Requirements

- Python 3.11+ (stdlib only — no external dependencies for the demo)
- `anthropic` SDK (optional, for LLM-as-Judge): `pip install anthropic`

---

## The Article

**[Vibe Coding is 10% Prompting, 90% Harness Engineering](./new-Medium_article.md)**

*If this saved you from a 2:47am debugging session, share it with the engineer who needs to read it.*

---

## License

MIT — use these patterns in your team, cite the source.

*[Amarnath Byakod](https://medium.com/@abyakod) — Architect at Micron Technology.*
