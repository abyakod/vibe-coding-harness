"""
VibeSafe Harness — URL Shortener (Engineered Build)

Written from context_spec.md BEFORE app.py was written.
The spec defines correctness. The harness enforces it.

Run:
    python3 test_harness.py
"""

import sys
import threading


def _green(s):  return f"\033[92m{s}\033[0m"
def _red(s):    return f"\033[91m{s}\033[0m"
def _dim(s):    return f"\033[2m{s}\033[0m"

PASS = _green("✓")
FAIL = _red("✗")


class ShortenerHarness:

    def __init__(self):
        self.passed = 0
        self.failed = 0

    def run_test(self, layer: str, name: str, fn):
        try:
            fn()
            print(f"  {PASS} {_dim(f'[{layer:<8}]')} {name}")
            self.passed += 1
        except Exception as e:
            print(f"  {FAIL} {_dim(f'[{layer:<8}]')} {name}")
            print(f"           {_red(f'→ {e}')}")
            self.failed += 1

    def assert_eq(self, got, expected, msg=""):
        if got != expected:
            raise AssertionError(f"{msg}: expected {expected!r}, got {got!r}")

    def assert_none(self, val, msg=""):
        if val is not None:
            raise AssertionError(f"{msg}: expected None, got {val!r}")

    def assert_true(self, val, msg=""):
        if not val:
            raise AssertionError(f"{msg}: expected True, got {val!r}")

    def assert_error(self, fn, exc_type):
        try:
            fn()
            raise AssertionError(f"Expected {exc_type.__name__} but none raised")
        except exc_type:
            pass

    # ── Layer 1: Smoke Tests ───────────────────────────────────────────────

    def layer_1_smoke(self):
        print("\nLayer 1: Smoke Tests")
        from app import URLShortener

        self.run_test("SMOKE", "module imports without error", lambda: None)
        self.run_test("SMOKE", "URLShortener() initializes",
            lambda: URLShortener(":memory:"))
        self.run_test("SMOKE", "list_all() on empty DB returns []",
            lambda: self.assert_eq(URLShortener(":memory:").list_all(), []))

    # ── Layer 2: Edge Case Tests ───────────────────────────────────────────

    def layer_2_edge_cases(self):
        print("\nLayer 2: Edge Case Tests  (from context_spec.md)")
        from app import URLShortener

        s = URLShortener(":memory:")

        # URL validation
        self.run_test("EDGE", "empty URL → ValueError",
            lambda: self.assert_error(lambda: s.shorten(""), ValueError))
        self.run_test("EDGE", "whitespace-only URL → ValueError",
            lambda: self.assert_error(lambda: s.shorten("   "), ValueError))
        self.run_test("EDGE", "no scheme → ValueError",
            lambda: self.assert_error(lambda: s.shorten("example.com"), ValueError))
        self.run_test("EDGE", "just text → ValueError",
            lambda: self.assert_error(lambda: s.shorten("not a url"), ValueError))
        self.run_test("EDGE", "URL > 2048 chars → ValueError",
            lambda: self.assert_error(
                lambda: s.shorten("https://x.com/" + "a" * 2048), ValueError))

        # Idempotency — the consistency killer
        link1 = s.shorten("https://example.com/page1")
        link2 = s.shorten("https://example.com/page1")
        self.run_test("EDGE", "duplicate URL shorten is idempotent — same code returned",
            lambda: self.assert_eq(link1.code, link2.code))
        self.run_test("EDGE", "duplicate URL shorten — same id returned",
            lambda: self.assert_eq(link1.id, link2.id))

        # Resolve/stats unknown codes
        self.run_test("EDGE", "resolve() unknown code → None",
            lambda: self.assert_none(s.resolve("ZZZZZZ")))
        self.run_test("EDGE", "stats() unknown code → None",
            lambda: self.assert_none(s.stats("ZZZZZZ")))
        self.run_test("EDGE", "6-char code — correct length enforced",
            lambda: self.assert_eq(len(s.shorten("https://length-test.example.com").code), 6))

    # ── Layer 3: Contract Tests ────────────────────────────────────────────

    def layer_3_contracts(self):
        print("\nLayer 3: Contract Tests  (data model from context_spec.md)")
        from app import URLShortener, ShortLink

        s = URLShortener(":memory:")
        link = s.shorten("https://example.com/test")

        self.run_test("CONTRACT", "shorten() returns a ShortLink",
            lambda: self.assert_eq(type(link).__name__, "ShortLink"))
        self.run_test("CONTRACT", "ShortLink is immutable (frozen dataclass)",
            lambda: self.assert_error(lambda: setattr(link, "url", "x"), Exception))
        self.run_test("CONTRACT", "code is 6 characters",
            lambda: self.assert_eq(len(link.code), 6))
        self.run_test("CONTRACT", "initial clicks is 0",
            lambda: self.assert_eq(link.clicks, 0))
        self.run_test("CONTRACT", "url is stored as-is (not modified)",
            lambda: self.assert_eq(link.url, "https://example.com/test"))
        self.run_test("CONTRACT", "created_at is set",
            lambda: self.assert_true(link.created_at is not None))
        self.run_test("CONTRACT", "id is a non-empty string",
            lambda: self.assert_true(len(link.id) > 0))

    # ── Layer 4: Acceptance Tests ──────────────────────────────────────────

    def layer_4_acceptance(self):
        print("\nLayer 4: Acceptance Tests  (Definition of Done)")
        from app import URLShortener
        import tempfile, os

        # Persistence across restarts
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
            db = f.name
        try:
            s1 = URLShortener(db)
            link = s1.shorten("https://persist-test.com")
            code = link.code
            del s1
            s2 = URLShortener(db)
            self.run_test("ACCEPT", "links persist across URLShortener restarts",
                lambda: self.assert_eq(s2.resolve(code), "https://persist-test.com"))
        finally:
            os.unlink(db)

        # Resolve increments clicks
        s = URLShortener(":memory:")
        link = s.shorten("https://click-test.com")
        s.resolve(link.code)
        s.resolve(link.code)
        s.resolve(link.code)
        self.run_test("ACCEPT", "resolve() increments click count",
            lambda: self.assert_eq(s.stats(link.code).clicks, 3))

        # Resolve returns correct URL
        self.run_test("ACCEPT", "resolve() returns the original URL",
            lambda: self.assert_eq(s.resolve(link.code), "https://click-test.com"))

        # stats() does NOT increment clicks
        clicks_before = s.stats(link.code).clicks
        s.stats(link.code)
        self.run_test("ACCEPT", "stats() does NOT increment clicks",
            lambda: self.assert_eq(s.stats(link.code).clicks, clicks_before))

        # list_all contains all links
        s2 = URLShortener(":memory:")
        s2.shorten("https://a.com")
        s2.shorten("https://b.com")
        s2.shorten("https://c.com")
        self.run_test("ACCEPT", "list_all() returns all 3 links",
            lambda: self.assert_eq(len(s2.list_all()), 3))

        # Concurrent click counting — the race condition killer
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
            cdb = f.name
        try:
            sc = URLShortener(cdb)
            clink = sc.shorten("https://concurrent-test.com")
            ccode = clink.code
            errors = []

            def _click():
                try:
                    URLShortener(cdb).resolve(ccode)
                except Exception as ex:
                    errors.append(ex)

            threads = [threading.Thread(target=_click) for _ in range(20)]
            for t in threads: t.start()
            for t in threads: t.join()
            final = URLShortener(cdb).stats(ccode)
            self.run_test("ACCEPT", "20 concurrent resolves → clicks = 20 (atomic)",
                lambda: self.assert_eq(final.clicks, 20))
            self.run_test("ACCEPT", "concurrent resolves produce no errors",
                lambda: self.assert_eq(len(errors), 0))
        finally:
            os.unlink(cdb)

    # ── Runner ────────────────────────────────────────────────────────────

    def run(self):
        border = "═" * 65
        print(f"\n{border}")
        print("  VIBESAFE HARNESS — engineered/app.py (URLShortener)")
        print("  Written from: context_spec.md (before code was written)")
        print(border)

        self.layer_1_smoke()
        self.layer_2_edge_cases()
        self.layer_3_contracts()
        self.layer_4_acceptance()

        total = self.passed + self.failed
        print(f"\n{'─' * 65}")
        print(f"  Result: {self.passed}/{total} tests passed")
        if self.failed == 0:
            print(f"\n  {_green(f'✅  {self.passed}/{total} — CLEARED FOR LLM JUDGE')}")
            print(f"\n  Next: python ../llm_judge.py          # Requires ANTHROPIC_API_KEY")
            print(f"        open ../web/index.html            # Interactive dashboard")
        else:
            print(f"\n  {_red(f'❌  {self.failed} TESTS FAILED — DO NOT SHIP')}")
        print()
        return self.failed == 0


if __name__ == "__main__":
    ok = ShortenerHarness().run()
    sys.exit(0 if ok else 1)
