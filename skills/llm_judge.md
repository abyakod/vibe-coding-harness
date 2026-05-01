---
name: llm-judge
skill_type: bkm
depends_on: harness_engineering.md
applies_after: 4-layer harness passes
output_artifact: structured verdict — SHIP | SHIP WITH MINOR FIXES | DO NOT SHIP
---

# Skill: LLM-as-Judge + Human-as-Judge

> "The harness catches what you specified. The judge catches what you forgot to specify."

## What Is the Judge Layer?

The 4-layer harness validates **what you specified**. LLM-as-Judge catches what tests miss:
- SQL injection from f-string queries
- Sensitive data written to logs
- Race conditions in untested paths
- Function signatures that will be misused by callers
- Security anti-patterns that look correct on inspection

Run LLM-as-Judge **after** all 4 harness layers pass. It is not a replacement for the harness — it is the semantic layer that runs on top of it.

---

## When to Run Each Gate

```
Harness (L1-L4) passes
        │
        ▼
LLM-as-Judge runs automatically (before any human review)
        │
        ├─ DO NOT SHIP → fix issues, re-run harness → repeat
        ├─ SHIP WITH MINOR FIXES → address minors, open PR
        └─ SHIP → open PR
                │
                ▼
        Human-as-Judge (for specific triggers — see table below)
                │
                ▼
              Merge
```

---

## LLM-as-Judge — The Review Prompt

```python
REVIEW_PROMPT = """
[ROLE] Senior code reviewer. Find issues. Cite line numbers. Be ruthless.

[TASK]
  CRITICAL: data loss, security breach, crash risk, silent corruption
  MAJOR:    logic errors, broken contracts, missing validation
  MINOR:    style, readability, performance

[CONSTRAINT] Return valid JSON only:
{
  "critical": [{"line": N, "issue": "...", "fix": "..."}],
  "major": [...], "minor": [...],
  "verdict": "SHIP | SHIP WITH MINOR FIXES | DO NOT SHIP",
  "summary": "one sentence"
}

[CODE] {code}
"""
```

**Reference implementation:** `demo_app/llm_judge.py`

```bash
# Run it
export ANTHROPIC_API_KEY=sk-ant-...
python3 demo_app/llm_judge.py
```

---

## LLM-as-Judge: What It Catches

| Category | Examples |
|----------|---------|
| **Security** | SQL injection via f-string, hardcoded secrets, logging sensitive data |
| **Concurrency** | Race conditions not covered by concurrent tests, missing locks |
| **API Misuse** | Function signatures that invite incorrect calling patterns |
| **Silent Failures** | Swallowed exceptions, missing error propagation |
| **Data Integrity** | Mutable objects returned by reference, missing atomicity |

---

## Human-as-Judge — Trigger Table

LLM-as-Judge runs in CI — automated, fast, catches 80% of issues.
Human-as-Judge is the final gate for decisions that require judgment:

| Trigger | Human Reviewer Required |
|---------|------------------------|
| New data model or schema change | Tech Lead / DBA |
| External API integration | Security + Platform team |
| Code touching auth, payments, health data | Product + Engineering Lead |
| Any change to the harness itself | Senior Engineer |
| Code that runs with elevated privileges | Security review |

---

## PR Gate Template

Include this block in every PR description:

```markdown
## PR Review Gate
🔬 Harness: 27/27 passing
🤖 LLM Judge verdict: SHIP WITH MINOR FIXES

What the AI built: [plain English, one paragraph]
Decisions I made (not AI): [list]
What needs your eyes: [specific concern]
```

---

## Hard Rules

- **CRITICAL issues are blockers** — resolve before merging, always
- **Do not open a PR before running LLM-as-Judge** — it runs first
- **If verdict is DO NOT SHIP** — re-run the harness after fixes; don't skip
- **MINOR issues** — address before merge unless explicitly deferred with a `docs/technical-debt.md` entry

---

## Anti-patterns

❌ Running LLM-as-Judge before the harness passes — fix what tests catch first  
❌ Ignoring CRITICAL issues because "it's just a demo"  
❌ Using LLM-as-Judge output as a substitute for human review on auth/payments/health code  
❌ Treating SHIP WITH MINOR FIXES as full SHIP without addressing the minors  

---

## Output Checklist

Before opening any PR for AI-generated code:
- [ ] All 4 harness layers pass (test_harness.py exits 0)
- [ ] LLM-as-Judge ran and returned SHIP or SHIP WITH MINOR FIXES
- [ ] All CRITICAL issues from LLM-as-Judge are resolved
- [ ] Human reviewer assigned for applicable trigger conditions
- [ ] PR description includes Review Gate block with harness count and LLM verdict
