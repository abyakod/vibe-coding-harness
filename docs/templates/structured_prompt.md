# Structured Prompt Template

> Use this template for every production feature prompt.
> Freehand prompting is for exploration. Production features get structured prompts.
> Copy, fill in the sections, paste as your first message (after the context pack).

---

## The 4-Section Pattern

```
[ROLE]         Who is the AI in this session?
[CONTEXT]      What does it need to know? (paste from context pack)
[TASK]         What exactly are you asking it to do? One thing.
[CONSTRAINTS]  What are the hard rules it cannot break?
```

---

## Template: Feature Implementation

```
[ROLE]
Senior [language] engineer. Type hints required. No bare exceptions.
Parameterized SQL only. Docstrings on all public methods.
Ask before adding dependencies.

[CONTEXT]
Data model:
  [EntityName]: { [field]: [type], [field]: [type], ... }

Database: [SQLite / PostgreSQL] via [sqlite3 / asyncpg / SQLAlchemy]
Invariant: [key architectural constraint — e.g., "status is a strict enum"]

Decisions already made (do not revisit):
- [Decision] (decided [date])
- [Decision] (decided [date])

[TASK]
Implement [method_name]([params]) -> [return_type] on [ClassName].
[Requirement 1 — one sentence]
[Requirement 2 — one sentence]
[Requirement 3 — one sentence]

[CONSTRAINTS]
- Max [N] lines
- [Error type] with descriptive message for all validation failures
- Parameterized query only — no string interpolation in SQL
- Must pass test_harness.py [layer_1 and layer_2] without modification
```

---

## Template: Code Review (LLM-as-Judge)

```
[ROLE]
Senior code reviewer. Find issues. Cite line numbers. Be ruthless.
Your job is to find problems, not to praise.

[TASK]
  CRITICAL: data loss, security breach, crash risk, silent corruption
  MAJOR:    logic errors, broken contracts, missing validation
  MINOR:    style, readability, performance

[CONSTRAINT]
Return valid JSON only:
{
  "critical": [{"line": N, "issue": "...", "fix": "..."}],
  "major": [...], "minor": [...],
  "verdict": "SHIP | SHIP WITH MINOR FIXES | DO NOT SHIP",
  "summary": "one sentence"
}

[CODE]
[paste code here]
```

---

## Template: Edge Case Discovery

```
[ROLE]
Hostile QA engineer. Your job is to break the code.

[CONTEXT]
Feature: [name and one-paragraph description]
Data model: [compact data model]

[TASK]
Generate 10 edge cases that could break or produce incorrect behavior.
For each case:
  - Input: [what you'd pass in]
  - Expected: [what should happen]
  - Failure mode: [what might actually happen]
  - Severity: CRITICAL / HIGH / MEDIUM / LOW

[CONSTRAINTS]
- Focus on: empty inputs, boundary values, concurrent access, malformed data,
  unicode, very large inputs, injection attacks, state machine violations
- Do not generate test code. Only describe the cases.
- Number each case 1–10.

[FUNCTION]
[paste function here]
```

---

## Template: Targeted Refactor

```
[ROLE]
Senior engineer doing a targeted refactor.
Change the minimum necessary. Do not gold-plate.

[CONTEXT]
[paste context pack]

Problem:
[describe the specific issue — one paragraph]

[TASK]
Refactor ONLY [method_name] to fix the described problem.
Do not change the method signature.
Do not change any other methods.

[CONSTRAINTS]
- Max [N] lines changed
- Must pass the existing harness without modification
- Add a comment explaining the change
- Do not introduce new dependencies
```

---

## Rules for Using These Templates

1. **One TASK per prompt** — split multi-step work across sessions
2. **Paste the harness** — end implementation prompts with the relevant harness layers
3. **State the constraint first** — if something is non-negotiable, put it in CONSTRAINTS, not TASK
4. **No "do whatever you think is best"** — that's a freehand prompt, not a structured one

---

*Framework: [github.com/abyakod/vibe-coding-harness](https://github.com/abyakod/vibe-coding-harness)*
