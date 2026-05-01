---
name: prompt-patterns
skill_type: bkm
depends_on: context_engineering.md
applies_during: every AI coding session
output_artifact: structured prompts, LLM-as-Judge reports, Human review gates
---

# Skill: Prompt Patterns + Judge Framework

> "A prompt is a specification. Treat it like one."

## The Two Failure Modes of Prompting

### Failure Mode 1: Freehand Prompting
"Hey, can you write a task manager for me?"
→ AI builds a plausible demo. Missing: validation, persistence, auth, error handling.
→ Works in the demo. Fails in production.

### Failure Mode 2: Over-prompting
Stuffing 500 lines of context into a single prompt and hoping the AI holds it all.
→ AI truncates, hallucinates, loses track of constraints.
→ Output is partially correct and mostly unreviewable.

**The solution: structured prompt templates + a judge layer.**

---

## The Prompt Anatomy

Every production prompt has exactly 4 sections:

```
[ROLE] → Who is the AI in this context?
[CONTEXT] → What does it need to know? (from context pack)
[TASK] → What exactly are you asking it to do? (one thing)
[CONSTRAINTS] → What are the hard rules it cannot break?
```

---

## Prompt Template Library

### Template 1: Feature Implementation Prompt
```
[ROLE]
You are a senior Python engineer building the backend for a task management app.
You write clean, type-safe, well-documented code. You never add dependencies
without explicit approval.

[CONTEXT]
Data model:
  Task: { id: str (uuid4), title: str, status: Literal["TODO","DONE","ARCHIVED"],
          created_at: datetime, user_id: str }

Existing code structure:
  - app.py: TaskManager class with create/get/list/complete/archive/delete methods
  - Uses SQLite (file: tasks.db) with sqlite3 stdlib — no ORM
  - Decisions already made: no soft deletes, no pagination in v1

[TASK]
Implement the `create(title: str) -> Task` method on TaskManager.
Requirements:
  - Validate title: non-empty, max 500 chars, strip whitespace
  - Generate id with uuid4
  - Set created_at to UTC now
  - Persist to SQLite
  - Return the full Task object

[CONSTRAINTS]
- Max 60 lines of code
- Must include type hints and docstring
- Must raise ValueError with a descriptive message for validation failures
- No try/except that swallows exceptions silently
- Do not modify the database schema
```

---

### Template 2: Code Review Prompt (LLM-as-Judge)
```
[ROLE]
You are a senior code reviewer specializing in production readiness and security.
Your job is to find issues, not to praise. Be specific and actionable.

[CONTEXT]
This code was AI-generated for the following feature:
  [paste one paragraph from context_spec.md]

Coding standards enforced:
  - Type hints required on all functions
  - No bare except clauses
  - Error messages must be user-actionable
  - No hardcoded secrets or credentials
  - SQLite operations must use parameterized queries (no f-string SQL)

[TASK]
Review the following code and produce a structured report:
  1. CRITICAL issues (block shipping — security, data loss, crash risks)
  2. MAJOR issues (must fix before merge — logic errors, missing validation)
  3. MINOR issues (should fix — style, readability, performance)
  4. VERDICT: SHIP / DO NOT SHIP / SHIP WITH MINOR FIXES

[CONSTRAINTS]
- Do not rewrite the code. Only identify issues.
- Every issue must cite the specific line number and explain the risk.
- Every issue must include a one-line fix suggestion.
- If you find no issues in a category, say "None found."

[CODE TO REVIEW]
[paste AI-generated code here]
```

---

### Template 3: Edge Case Discovery Prompt
```
[ROLE]
You are a hostile QA engineer. Your job is to break the code.

[CONTEXT]
Feature: [name and one-paragraph description]
Data model: [compact data model]

[TASK]
Generate 15 edge cases that could break or produce incorrect behavior
in the following function. For each case:
  - Describe the input
  - Describe what SHOULD happen (expected behavior)
  - Describe what MIGHT happen (failure mode)
  - Rate severity: CRITICAL / HIGH / MEDIUM / LOW

[CONSTRAINTS]
- Focus on: empty inputs, boundary values, concurrent access, malformed data,
  unicode, very large inputs, injection attacks, state machine violations
- Do not generate test code. Only describe the cases.
- Number each case 1–15.

[FUNCTION TO ATTACK]
[paste function here]
```

---

### Template 4: Refactoring Prompt
```
[ROLE]
You are a senior engineer doing a targeted refactor. You change the minimum
necessary to achieve the goal. You do not gold-plate.

[CONTEXT]
[paste context pack]

Problem with the current code:
  [describe the specific issue — e.g., "the list_tasks method does a full table
   scan every call, causing performance degradation with >10,000 tasks"]

[TASK]
Refactor ONLY the list_tasks method to fix the described problem.
Do not change the method signature.
Do not change any other methods.
Do not change the database schema.

[CONSTRAINTS]
- Max diff: 30 lines changed
- Must pass the existing harness without modification
- Add a comment explaining the optimization
- Do not introduce new dependencies
```

---

## The Judge Framework

### Layer 5: LLM-as-Judge (Automated Semantic Review)

Run after Layer 4 (acceptance tests) pass. This is the semantic quality gate.

**What LLM-as-Judge catches that automated tests miss:**
- SQL injection vulnerabilities from string interpolation
- Race conditions that tests don't trigger
- Inconsistent error handling patterns
- Functions that are technically correct but dangerously confusing
- Security anti-patterns (logging sensitive data, weak randomness)

**How to run it:**
```python
# judge/llm_judge.py
import anthropic

def run_llm_judge(code: str, context_spec: str, model="claude-opus-4-5") -> dict:
    """
    Runs LLM-as-Judge on AI-generated code.
    Returns a structured verdict: SHIP / DO NOT SHIP / SHIP WITH FIXES
    """
    client = anthropic.Anthropic()

    prompt = f"""
[ROLE] Senior code reviewer. Find issues, not praise. Be specific.

[CONTEXT SPEC]
{context_spec}

[TASK] Produce a structured review with:
1. CRITICAL (block ship): security, data loss, crashes
2. MAJOR (fix before merge): logic errors, missing validation
3. MINOR (should fix): style, readability
4. VERDICT: SHIP / DO NOT SHIP / SHIP WITH MINOR FIXES

[CODE]
{code}

Format response as JSON: {{
  "critical": [{{"line": N, "issue": "...", "fix": "..."}}],
  "major": [...],
  "minor": [...],
  "verdict": "SHIP|DO NOT SHIP|SHIP WITH MINOR FIXES",
  "summary": "One sentence verdict rationale"
}}
"""
    response = client.messages.create(
        model=model,
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}]
    )

    import json
    return json.loads(response.content[0].text)


def gate_on_verdict(verdict: dict) -> bool:
    """Returns True if code is safe to ship."""
    if verdict["verdict"] == "DO NOT SHIP":
        print(f"⛔ LLM Judge: DO NOT SHIP")
        print(f"   {verdict['summary']}")
        for issue in verdict["critical"]:
            print(f"   CRITICAL L{issue['line']}: {issue['issue']}")
        return False
    if verdict["critical"]:
        print(f"⛔ LLM Judge: CRITICAL ISSUES FOUND")
        return False
    print(f"✅ LLM Judge: {verdict['verdict']}")
    return True
```

**CI Integration:**
```bash
# In your CI pipeline — runs AFTER automated harness
python judge/llm_judge.py --file demo_app/engineered/app.py \
                           --spec demo_app/engineered/context_spec.md
```

---

### Human-as-Judge: When and How

LLM-as-Judge runs in CI — automated, fast, catches 80% of issues.
**Human-as-Judge is the final gate for decisions that require judgment:**

| Trigger | Human Judge Review Required |
|---|---|
| New data model or schema change | DBA / Tech Lead |
| External API integration | Security + Platform team |
| Business logic that touches money, health, or auth | Product + Engineering Lead |
| Code that will run with elevated privileges | Security review |
| Any change to the harness itself | Senior Engineer |

**Human Review Prompt (include in every PR description):**
```markdown
## Human Review Gate Checklist

🤖 LLM Judge Verdict: [SHIP / SHIP WITH MINOR FIXES / DO NOT SHIP]
🔬 Harness: [X/Y tests passing]

### What the AI built (one paragraph plain English):
[...]

### Decisions I overrode or made manually:
[...]

### What I'm uncertain about (requires your eyes specifically):
[...]

### Edge cases I intentionally deferred to v2:
[...]
```

---

## The Full Pipeline

```
Write     → Load       → Structured → LLM      → Harness  → LLM-as  → Human
context      context      prompt        generates   (L1-L4)    Judge     judge
spec.md      pack         (template)    code        passes     (L5)      gate
                                                               ↓
                                                         ✅ SHIP TO PROD
```

---

## Output Checklist

Before shipping any AI-generated feature:
- [ ] Used a structured prompt template (not freehand)
- [ ] LLM-as-Judge ran and returned SHIP or SHIP WITH MINOR FIXES
- [ ] All CRITICAL issues from LLM judge are resolved
- [ ] Human review PR checklist is filled out
- [ ] Human reviewer signed off for applicable trigger conditions
