---
name: context-engineering
skill_type: bkm
depends_on: product_planning.md
applies_before: every AI coding session
output_artifact: anchored AI session with loaded context file + context pack
---

# Skill: Context Engineering

> "The AI is only as good as the context you give it. Garbage in, hallucination out."

## What Is Context Engineering?

Context Engineering is the discipline of **deliberately curating what goes into an AI's context window**
before and during a coding session. It is not about writing better prompts.
It is about ensuring the AI operates with **complete, accurate, and relevant information**
rather than filling gaps with plausible-sounding guesses.

It lives in two places:
- Your **context file** — permanent, loads every session automatically
- Your **context pack** — today's session briefing, scoped to this feature

---

## The Context Decay Problem

Every AI session starts fresh. Within a long session, early decisions get pushed out of the window.
The AI begins to **contradict itself, forget constraints, and hallucinate** alternatives to decisions
already made 50 messages ago.

This is not a bug — it is physics. Context windows have limits.
Context Engineering is how you fight back.

---

## The Context File — Your Project's Permanent Memory

`CLAUDE.md` (Claude Code), `.cursor/rules/*.mdc` (Cursor), `.windsurf/rules` (Windsurf),
or `.github/copilot-instructions.md` (GitHub Copilot) — depending on your tool.

Think of it as the onboarding document for a brilliant new hire who forgets everything overnight.

**What belongs here:** things the AI **cannot infer from the code** — your invariants,
frozen files, non-obvious architectural decisions, custom tooling commands.

**What does NOT belong here:** code style (the AI reads your existing code), obvious conventions,
anything you can express in a linter rule.

**Keep it under 200 lines.** A 2026 ETH Zurich study found frontier models reliably follow
~150-200 instructions before instruction-following degrades uniformly. Every line competes
for the model's attention budget.

```markdown
# [Project Name] — Project Context

## Stack
[Language] · [Framework] · [Database] · [Test runner]

## Key Invariants (never violate)
- [Invariant 1]
- [Invariant 2]
- [Invariant 3]

## Current Sprint
Working on: [feature] in [file path]
FROZEN (do not modify): [file] — [reason + date]

## Non-obvious Commands
- `make test-unit` — runs only unit tests (fast, no DB)
- `make lint` — ruff + mypy in sequence

## Known Tech Debt (do not extend)
- [file] — [reason, removal target]
```

---

## The Context Pack — Today's Session Briefing

A **Context Pack** is a scoped briefing you paste as the first message of every session.
It is derived from your context file and `context_spec.md`, but scoped to today's goal only.

### Context Pack Structure

```markdown
# Session Context — [YYYY-MM-DD]

## Role
[Language] engineer. No bare exceptions. Parameterized SQL only.
Docstrings on all public methods. Ask before adding dependencies.

## Data Model
[EntityName]: { [field]: [type], [field]: [type], ... }

## Decisions Already Made ← do not revisit
- [Tech choice] — [reason] (decided [date])
- [Tech choice] — [reason] (decided [date])

## Today's Goal
[One sentence: exactly one feature, one layer, one testable deliverable.]
Nothing else. One method. One session.

## Files in Scope
- [path/to/file.py] (MODIFY — [method] only)
- [path/to/test.py] (EXTEND — [layer] only)
```

---

## The 5 Laws of Context Engineering

### Law 1: Re-Anchor Every Session
Never say "continue where we left off." The AI does not remember.
Always load your context file + session context pack as the first message.

### Law 2: Scope the Window Aggressively
Only include files and decisions relevant to **today's goal**.
Irrelevant context wastes tokens and degrades instruction-following.

### Law 3: Log Decisions Immediately
Every time the AI proposes and you accept an architectural decision,
update the context file (CLAUDE.md or equivalent) immediately.
This prevents the AI from contradicting itself in a future session.

### Law 4: One Concern Per Session
One feature, one layer, one testable deliverable per session.
Do not build data layer + API + UI in a single session.

### Law 5: Validate, Don't Trust
After every significant AI output, run the harness (`skills/harness_engineering.md`).
Do not visually inspect and approve. Run the test. Trust the harness.

---

## Context Engineering Workflow

```
Session Start:
  1. Load context_spec.md
  2. Build session-scoped context pack (5–10 min)
  3. Open AI session, paste context pack as first message
  4. State the session goal explicitly
  5. Set max response length constraint in the pack

During Session:
  6. After each AI response → run harness
  7. After each accepted decision → log it in context pack
  8. If context grows long (>20 exchanges) → start a new session with updated context pack

Session End:
  9. Update context_spec.md with decisions made
  10. Commit context_spec.md alongside any code changes
```

---

## Context Smells (Warning Signs)

| Signal | What It Means |
|---|---|
| AI contradicts an earlier decision | Context has drifted — reload the pack |
| AI suggests a library you've already rejected | Lost context — re-anchor |
| AI output gets increasingly verbose | Window is filling — start a new session |
| AI asks "what framework are you using?" | You forgot to include it in the context pack |
| AI rewrites code you just approved | Unclear scope — tighten `Files in Scope` |

---

## Output Checklist

Before starting any AI session:
- [ ] Context pack is freshly written for this session
- [ ] Session goal is one sentence
- [ ] Data model is explicit and compact
- [ ] "Decisions Already Made" is up to date
- [ ] Files in scope are explicitly listed
- [ ] Max response length constraint is set
