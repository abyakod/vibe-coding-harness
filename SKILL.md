---
name: vibe-coding-bkm
version: 2.0.0
description: >
  Production-grade Best Known Methods (BKMs) for AI-assisted software development.
  These skills encode the discipline that separates "it worked in my demo" from
  "it runs in production for 10,000 users."

  Title: Vibe Coding is 10% Prompting, 90% Harness Engineering

skills:
  - skills/product_planning.md
  - skills/context_engineering.md
  - skills/harness_engineering.md
  - skills/prompt_patterns.md
  - skills/llm_judge.md

when_to_use: >
  Apply this skill set BEFORE writing a single line of AI-assisted code.
  The skills are sequential — do not skip to prompt_patterns without completing
  product_planning and context_engineering first.
  Run llm_judge after the harness passes.
---

# Vibe Coding BKM — Master Skill

## The Core Thesis

Everyone is vibe coding. The AI writes 200 lines in 3 seconds, the demo works,
and you feel like a 10× engineer. Then you go to production.

**The brutal truth:** Most vibe-coded software fails not at the AI step — it fails
at everything that surrounds it. No spec, no context discipline, no harness, no plan.
You handed the wheel to a brilliant intern who has never met your users.

This skill system enforces the discipline that makes vibe coding **actually work at scale.**

---

## The 5 BKMs at a Glance

| # | BKM | What It Prevents | Artifact |
|---|-----|-----------------|---------|
| 1 | **Product Planning First** | Building the wrong thing at 10× speed | `context_spec.md` |
| 2 | **Context Engineering** | Context drift, contradictory sessions | `CLAUDE.md` + session context pack |
| 3 | **Harness Engineering** | Unvalidated AI output shipping to production | `test_harness.py` (written first) |
| 4 | **Structured Prompt Pattern** | 7 bugs from 1 freehand prompt | `[ROLE][CONTEXT][TASK][CONSTRAINTS]` |
| 5 | **LLM-as-Judge + Human Gate** | Semantic issues tests can't reach | `llm_judge.py` + PR gate template |

---

## How to Apply These Skills

### Step 1 — Read `skills/product_planning.md`
Define what you are building BEFORE opening any AI chat.
Output: a `context_spec.md` (PRD + schema + constraints + acceptance criteria).

### Step 2 — Read `skills/context_engineering.md`
Load the right context into the AI's window BEFORE every session.
Two artifacts: your **context file** (permanent, every session) and your **context pack** (today's briefing).
Never start a session from scratch. Always re-anchor the AI.

### Step 3 — Read `skills/harness_engineering.md`
Build a 4-layer test harness to validate every major AI output.
Write the harness BEFORE writing the code. If it fails, nothing ships.

### Step 4 — Read `skills/prompt_patterns.md`
Use the `[ROLE][CONTEXT][TASK][CONSTRAINTS]` structured prompt template.
Never prompt freehand for production features.

### Step 5 — Read `skills/llm_judge.md`
After the harness passes, run LLM-as-Judge for semantic review.
Then apply the Human-as-Judge gate for data models, auth, and external APIs.
Refer to `demo_app/` for the full reference implementation.

---

## Skill Dependency Graph

```
product_planning.md
       │
       ▼
context_engineering.md  ──────────────────┐
       │                                  │
       ▼                                  ▼
harness_engineering.md            prompt_patterns.md
       │                                  │
       └──────────────┬───────────────────┘
                      ▼
              llm_judge.md  ← runs after harness passes
                      │
                      ▼
              your production feature
```

---

## Anti-Pattern Hall of Shame

| Anti-Pattern | What Goes Wrong |
|---|---|
| Start prompting without a spec | AI builds a plausible but wrong system |
| New chat session per feature | AI loses all prior decisions and constraints |
| No tests, "it looks right" | Subtle bugs ship silently |
| Prompt until it looks good | Convergence theater — it passes the eye test, not the harness |
| Let the AI write the harness | It writes tests it already knows it can pass |
| One mega-prompt for everything | AI hallucinates to fill gaps in your knowledge |

---

## Quick Reference

```
Before writing code:     → skills/product_planning.md
Before every AI session: → skills/context_engineering.md
After every AI output:   → skills/harness_engineering.md
When writing any prompt: → skills/prompt_patterns.md
Before opening any PR:   → skills/llm_judge.md
```
