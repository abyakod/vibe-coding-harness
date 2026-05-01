---
name: harness-engineering
skill_type: bkm
depends_on: context_engineering.md
applies_after: every significant AI output
output_artifact: automated test harness that validates AI-generated code
---

# Skill: Harness Engineering

> "The harness is not a safety net. It is the release gate. Nothing ships without passing it."

## What Is Harness Engineering?

Harness Engineering is the practice of building **automated validation infrastructure**
specifically designed to gate the output of AI-assisted development.

A harness is not just unit tests. It is a multi-layer validation system that checks:
1. **Correctness** — Does the code do what the spec says?
2. **Constraint compliance** — Does it honour the decisions already made?
3. **Regression safety** — Did this change break anything that worked before?
4. **Production readiness** — Error handling, type safety, edge cases.

---

## Why AI Output Needs a Special Harness

Human-written code fails in known, human-shaped ways.
AI-generated code fails in **statistically plausible but logically broken ways**:
- Functions that look correct but handle edge cases wrong
- API calls that compile but reference hallucinated parameters
- Logic that passes the happy path but catastrophically fails under load
- Security holes in code that looks completely fine on inspection

Visual review is insufficient. You must run the harness.

---

## The 4-Layer Harness Model

```
┌─────────────────────────────────────────────┐
│  Layer 4: Acceptance Tests                  │  <- Spec acceptance criteria
│  (Does it fulfil the context_spec.md?)      │
├─────────────────────────────────────────────┤
│  Layer 3: Contract Tests                    │  <- API shape, data model
│  (Does it honour agreed interfaces?)        │
├─────────────────────────────────────────────┤
│  Layer 2: Edge Case Tests                   │  <- Documented edge cases
│  (Does it handle the hard stuff?)           │
├─────────────────────────────────────────────┤
│  Layer 1: Smoke Tests                       │  <- Core import + basic call
│  (Does it even run?)                        │
└─────────────────────────────────────────────┘
         Run bottom-up. Fail fast.
```

---

## Harness Template (Python)

```python
"""
Harness: [Feature Name]
Validates AI-generated code against context_spec.md acceptance criteria.
Run: python test_harness.py
All tests must pass before any code is committed.
"""

import sys
import traceback
from dataclasses import dataclass
from typing import List, Callable


@dataclass
class HarnessResult:
    layer: str
    test_name: str
    passed: bool
    error: str = ""


class VibeCodingHarness:
    """Base harness class — extend for every AI-generated module."""

    def __init__(self, module_name: str):
        self.module_name = module_name
        self.results: List[HarnessResult] = []

    def run_test(self, layer: str, test_name: str, fn: Callable) -> bool:
        try:
            fn()
            self.results.append(HarnessResult(layer, test_name, True))
            print(f"  ✓ [{layer}] {test_name}")
            return True
        except Exception as e:
            self.results.append(HarnessResult(layer, test_name, False, str(e)))
            print(f"  ✗ [{layer}] {test_name}")
            print(f"    └─ {e}")
            return False

    def run_all(self) -> bool:
        print(f"\n{'='*60}")
        print(f"  HARNESS: {self.module_name}")
        print(f"{'='*60}")

        self.layer_1_smoke()
        self.layer_2_edge_cases()
        self.layer_3_contracts()
        self.layer_4_acceptance()

        passed = sum(1 for r in self.results if r.passed)
        total = len(self.results)
        print(f"\n  Result: {passed}/{total} tests passed")

        if passed < total:
            print("\n  FAILED TESTS:")
            for r in self.results:
                if not r.passed:
                    print(f"  ✗ [{r.layer}] {r.test_name}: {r.error}")
            print(f"\n  ⛔ HARNESS FAILED — DO NOT SHIP\n")
            return False

        print(f"\n  ✅ ALL TESTS PASSED — READY TO SHIP\n")
        return True

    def layer_1_smoke(self): pass
    def layer_2_edge_cases(self): pass
    def layer_3_contracts(self): pass
    def layer_4_acceptance(self): pass


# --- Example: Task Manager Harness ---

class TaskManagerHarness(VibeCodingHarness):

    def __init__(self):
        super().__init__("Task Manager (engineered/app.py)")
        from demo_app.engineered import app
        self.app = app

    def layer_1_smoke(self):
        """Does it even import and initialize?"""
        self.run_test("SMOKE", "module imports cleanly",
            lambda: __import__('demo_app.engineered.app'))
        self.run_test("SMOKE", "TaskManager initializes",
            lambda: self.app.TaskManager())

    def layer_2_edge_cases(self):
        """Documented edge cases from context_spec.md"""
        tm = self.app.TaskManager()

        self.run_test("EDGE", "empty title raises ValueError",
            lambda: self._expect_error(lambda: tm.create(""), ValueError))
        self.run_test("EDGE", "title > 500 chars raises ValueError",
            lambda: self._expect_error(lambda: tm.create("x"*501), ValueError))
        self.run_test("EDGE", "get nonexistent task returns None",
            lambda: assert_none(tm.get("nonexistent-id")))
        self.run_test("EDGE", "complete already-completed task is idempotent",
            lambda: self._idempotent_complete(tm))
        self.run_test("EDGE", "delete nonexistent task does not raise",
            lambda: tm.delete("nonexistent-id"))

    def layer_3_contracts(self):
        """Type safety and data model contracts"""
        tm = self.app.TaskManager()
        task = tm.create("Write harness")

        self.run_test("CONTRACT", "create returns Task with uuid id",
            lambda: assert_nonempty(task.id))
        self.run_test("CONTRACT", "task status is TODO on creation",
            lambda: assert_eq(task.status, "TODO"))
        self.run_test("CONTRACT", "created_at is set on creation",
            lambda: assert_nonempty(str(task.created_at)))
        self.run_test("CONTRACT", "task is retrievable by id",
            lambda: assert_eq(tm.get(task.id).title, "Write harness"))

    def layer_4_acceptance(self):
        """Acceptance criteria from context_spec.md"""
        tm = self.app.TaskManager()
        task = tm.create("Ship to prod")

        self.run_test("ACCEPT", "tasks persist after manager restart",
            lambda: self._test_persistence())
        self.run_test("ACCEPT", "task can be completed",
            lambda: assert_eq(tm.complete(task.id).status, "DONE"))
        self.run_test("ACCEPT", "task can be archived",
            lambda: assert_eq(tm.archive(task.id).status, "ARCHIVED"))
        self.run_test("ACCEPT", "list returns only active tasks by default",
            lambda: self._test_list_filtering(tm))

    def _expect_error(self, fn, error_type):
        try:
            fn()
            raise AssertionError(f"Expected {error_type.__name__} but got none")
        except error_type:
            pass

    def _idempotent_complete(self, tm):
        t = tm.create("Test")
        tm.complete(t.id)
        tm.complete(t.id)  # Should not raise

    def _test_persistence(self):
        tm1 = self.app.TaskManager()
        t = tm1.create("Persistent task")
        tm2 = self.app.TaskManager()  # Fresh instance
        assert tm2.get(t.id) is not None, "Task not found after restart"

    def _test_list_filtering(self, tm):
        t1 = tm.create("Active")
        t2 = tm.create("Archived")
        tm.archive(t2.id)
        active = tm.list_tasks()
        assert all(t.status != "ARCHIVED" for t in active)


# --- Assertion helpers ---
def assert_none(val):
    assert val is None, f"Expected None, got {val!r}"

def assert_nonempty(val):
    assert val, f"Expected non-empty, got {val!r}"

def assert_eq(a, b):
    assert a == b, f"Expected {b!r}, got {a!r}"


if __name__ == "__main__":
    harness = TaskManagerHarness()
    success = harness.run_all()
    sys.exit(0 if success else 1)
```

---

## Harness Engineering Principles

### Principle 1: Write the Harness BEFORE the Feature
Write the harness from the `context_spec.md` acceptance criteria **before asking the AI to write any code**.
Then use the harness as the final message to the AI:
*"Write code that passes this harness: [paste harness]"*

### Principle 2: Harness is Non-Negotiable
The harness is not aspirational. It is the **definition of done**.
Code that fails one test does not ship. Period.

### Principle 3: Harness Code Is Human-Written
Do not use AI to write your harnesses. The harness is how you keep the AI honest.
If the AI writes its own tests, it writes tests it knows it can pass.

### Principle 4: Commit the Harness First
In every PR: harness files are committed before feature files.
Reviewers can validate the harness independently of the implementation.

### Principle 5: Make Failures Loud
Harnesses should print clear, actionable failure messages.
`AssertionError: None is not True` is not acceptable.
`"Expected task status DONE, got TODO after calling complete()"` is acceptable.

---

## Output Checklist

Before shipping any AI-generated code:
- [ ] Layer 1 (smoke) passes
- [ ] Layer 2 (edge cases) all pass — one per documented edge case in context_spec.md
- [ ] Layer 3 (contracts) passes — data model shapes are correct
- [ ] Layer 4 (acceptance) passes — all acceptance criteria met
- [ ] Harness is committed to the repo alongside the feature code
- [ ] `CI=true python test_harness.py` exits with code 0
