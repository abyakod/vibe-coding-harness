---
name: product-planning-first
skill_type: bkm
applies_before: any AI-assisted feature development
output_artifact: context_spec.md
---

# Skill: Product Planning First

> "You are not too busy to write a spec. You are not busy enough to skip one."

## When to Apply

Apply this skill **before** opening Claude, ChatGPT, Copilot, or any AI coding assistant.
If you are thinking "I'll just describe it as I go" — STOP. Read this first.

---

## The PRD-First Rule

The single biggest cause of vibe coding failure is not bad prompts.
It is **building the right-looking wrong thing at 10× speed.**

An AI will happily build you a perfectly functional system that solves the wrong problem.
It cannot know your users, your existing architecture, your tech debt, or your constraints —
unless you tell it explicitly and precisely.

---

## The Context Spec Template

Create a `context_spec.md` file before every new feature or project.
This is your **single source of truth** for every AI session.

```markdown
# Context Spec: [Feature/Project Name]

## What Are We Building?
<!-- One paragraph. No jargon. If you can't write this, you don't know what you're building. -->

## Who Uses This?
<!-- User personas, roles, permissions -->

## What Problem Does It Solve?
<!-- The actual problem, not the solution. -->

## What Does Success Look Like?
<!-- Concrete, measurable acceptance criteria — not "it should work" -->
<!-- Example: "User can create a task in < 3 clicks, task persists after page refresh" -->

## System Constraints
<!-- Existing tech stack, APIs, data formats, performance budgets, auth model -->
<!-- Example: "Uses PostgreSQL 14, REST API, JWT auth, no new dependencies without review" -->

## Data Model
<!-- Key entities and their relationships. Simple is fine. Ambiguity is fatal. -->

## What Is OUT of Scope?
<!-- Explicit exclusions prevent feature creep during AI sessions -->

## Edge Cases & Error States
<!-- What happens when things go wrong? List at minimum 5. -->

## Definition of Done
<!-- Checklist that a harness or reviewer can verify programmatically -->
- [ ] Core happy path works end-to-end
- [ ] All listed edge cases handled
- [ ] No new dependencies without explicit approval
- [ ] Passes test harness
- [ ] Code is readable (not just functional)
```

---

## The Planning Phases

### Phase 1: Define (30 minutes minimum)
Write the context spec. Do not skip sections.
If a section feels unnecessary, that means you haven't thought about it yet.

### Phase 2: Validate the Spec (Before Coding)
Ask yourself:
- Can I explain this to a 5-year-old in one paragraph?
- Can I explain the data model on a whiteboard?
- Do I know exactly what "done" looks like before I start?

If any answer is "no" — do more planning.

### Phase 3: Identify the Risky Parts
Before prompting, mark which parts of your spec are:
- **Known** (you understand this well)
- **Uncertain** (you need to research or ask)
- **Assumed** (you think you know, but haven't verified)

Uncertain and Assumed parts require extra harness coverage.

---

## Anti-Patterns to Avoid

| Anti-Pattern | Impact |
|---|---|
| "I'll figure it out as I build" | You'll rebuild 3× |
| Spec is in your head, not written | AI works in context windows, not your head |
| Scope creep mid-session | AI forgets earlier decisions as context window fills |
| "It's a small feature" | Small features have large integration surfaces |
| No edge cases defined | AI ignores them; bugs ship |

---

## Output Checklist

Before moving to `context_engineering.md`, verify:
- [ ] `context_spec.md` exists and all sections are filled
- [ ] Acceptance criteria are concrete and testable
- [ ] Out-of-scope is explicitly listed
- [ ] At least 5 edge cases are documented
- [ ] The data model is written down (even if simple)
