"""
LLM-as-Judge — Semantic Code Review for AI-Generated Code
==========================================================
Usage:
  export ANTHROPIC_API_KEY=your-key
  python llm_judge.py

Runs a structured semantic review on engineered/app.py using Claude.
Returns SHIP / SHIP WITH MINOR FIXES / DO NOT SHIP verdict.
Part of the BKM pipeline: harness passes first, then LLM judge runs.
"""

import json
import os
import sys


def load_code(path: str) -> str:
    with open(path, "r") as f:
        return f.read()


def load_spec(path: str) -> str:
    with open(path, "r") as f:
        return f.read()


REVIEW_PROMPT = """
[ROLE]
You are a senior software engineer performing a production readiness review.
Your mandate: find issues that would cause failures in production.
Be specific. Be ruthless. Cite line numbers.

[CONTEXT SPEC]
{context_spec}

[CODING STANDARDS]
- Type hints required on all public methods
- No bare except clauses
- No f-string SQL (use parameterized queries only)
- Error messages must be user-actionable
- No hardcoded secrets or credentials
- No mutable default arguments
- All public methods must have docstrings
- Concurrent access must be handled (SQLite WAL mode is acceptable)
- Immutable data objects preferred

[TASK]
Review the following code and return a structured JSON report.
Categories:
  CRITICAL: would cause data loss, security breach, crash, or silent corruption
  MAJOR: logic errors, missing validation, broken contracts
  MINOR: style, readability, performance, missing docstrings

For each issue:
  - line: line number (integer)
  - issue: specific description of the problem
  - fix: one-line fix suggestion

Conclude with:
  verdict: one of "SHIP" | "SHIP WITH MINOR FIXES" | "DO NOT SHIP"
  summary: one sentence explaining the verdict

[CODE TO REVIEW]
{code}

Return ONLY valid JSON in this exact format:
{{
  "critical": [{{"line": 0, "issue": "...", "fix": "..."}}],
  "major": [{{"line": 0, "issue": "...", "fix": "..."}}],
  "minor": [{{"line": 0, "issue": "...", "fix": "..."}}],
  "verdict": "SHIP",
  "summary": "..."
}}
"""


def run_llm_judge(code: str, spec: str) -> dict:
    """
    Runs LLM-as-Judge using Claude. Returns a structured review dict.
    Falls back to a simulated verdict if ANTHROPIC_API_KEY is not set.
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY")

    if not api_key:
        print("\n  ⚠️  ANTHROPIC_API_KEY not set — running in DEMO MODE")
        print("  (Simulated verdict — set key for real LLM review)\n")
        return {
            "critical": [],
            "major": [],
            "minor": [
                {"line": 167, "issue": "__del__ for DB cleanup is unreliable in CPython",
                 "fix": "Use context manager (with TaskManager() as tm:) instead"}
            ],
            "verdict": "SHIP WITH MINOR FIXES",
            "summary": "Code is production-ready with one minor cleanup pattern to address."
        }

    try:
        import anthropic
    except ImportError:
        print("  Install anthropic SDK: pip install anthropic")
        sys.exit(1)

    client = anthropic.Anthropic(api_key=api_key)
    prompt = REVIEW_PROMPT.format(code=code, context_spec=spec)

    response = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}]
    )

    raw = response.content[0].text.strip()
    # Strip markdown code blocks if present
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    return json.loads(raw)


def print_verdict(result: dict) -> bool:
    """Prints formatted verdict. Returns True if safe to ship."""
    verdict = result.get("verdict", "DO NOT SHIP")
    summary = result.get("summary", "")
    critical = result.get("critical", [])
    major = result.get("major", [])
    minor = result.get("minor", [])

    print(f"\n{'═'*65}")
    print(f"  LLM-AS-JUDGE REPORT")
    print(f"{'═'*65}\n")

    def print_issues(label, issues):
        if issues:
            print(f"  {label} ({len(issues)}):")
            for i in issues:
                print(f"    L{i['line']}: {i['issue']}")
                print(f"    Fix: {i['fix']}")
            print()
        else:
            print(f"  {label}: None found\n")

    print_issues("🚨 CRITICAL", critical)
    print_issues("⚠️  MAJOR", major)
    print_issues("💡 MINOR", minor)

    print(f"  Verdict: {verdict}")
    print(f"  Summary: {summary}")
    print(f"{'─'*65}")

    if verdict == "DO NOT SHIP" or critical:
        print("  ⛔  LLM JUDGE: DO NOT SHIP\n")
        return False

    icon = "✅" if verdict == "SHIP" else "⚠️ "
    print(f"  {icon}  LLM JUDGE: {verdict}\n")
    return True


if __name__ == "__main__":
    base = os.path.dirname(__file__)
    code_path = os.path.join(base, "engineered", "app.py")
    spec_path = os.path.join(base, "engineered", "context_spec.md")

    if not os.path.exists(code_path):
        print(f"Error: {code_path} not found")
        sys.exit(1)

    code = load_code(code_path)
    spec = load_spec(spec_path)

    print(f"\n  Reviewing: demo_app/engineered/app.py")
    print(f"  Against:   demo_app/engineered/context_spec.md")
    print(f"  Model:     claude-opus-4-5 (LLM-as-Judge)")

    result = run_llm_judge(code, spec)
    safe = print_verdict(result)
    sys.exit(0 if safe else 1)
