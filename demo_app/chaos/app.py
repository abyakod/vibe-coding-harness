"""
Chaos URL Shortener — Built with 3 different freehand vibe-coding prompts.

Each "run" below represents what you get when you ask an AI to build a URL
shortener with no spec, no context pack, no harness. The output is different
every time — different bugs, different architectures, different failure modes.

This file composites the worst bugs from all three runs into one annotated
demo that shows WHY consistency matters.

Run 1 prompt: "build me a URL shortener in Python"
Run 2 prompt: "write a simple URL shortener with click tracking"
Run 3 prompt: "create a link shortener service in Python, return short codes"
"""

import hashlib
import random
import string
from datetime import datetime

# ── Global state. Every pod has its own copy. Restart = all links dead. ──

urls = {}      # short_code → {"url": ..., "clicks": ..., "created": ...}
counter = 0    # used in some runs for sequential codes

def shorten(url):
    """
    Shorten a URL. Returns a short code string.
    No validation, no collision handling, no persistence.
    """
    # Run 1 used random chars — collisions at scale
    # Run 2 used md5 hash[:6] — deterministic but still collides
    # Run 3 used a global counter — predictable, enumerable, not thread-safe
    #
    # Composited: using hash approach (most common AI output)
    code = hashlib.md5(url.encode()).hexdigest()[:6]   # ← collision risk: 16M codes
    urls[code] = {
        "url":     url,        # ← no validation: "not-a-url" accepted
        "clicks":  0,
        "created": datetime.now()
    }
    return code
    # ← if two different URLs produce same hash prefix, the second silently
    #   overwrites the first. The first URL's links are now broken forever.

def resolve(code):
    """Look up a short code and return the target URL."""
    if code in urls:
        urls[code]["clicks"] += 1   # ← not atomic: concurrent clicks lose counts
        return urls[code]["url"]    # ← no sanitization: stored XSS possible
    return None                     # ← None on missing, no error context

def stats(code):
    """Return click stats for a short code."""
    if code in urls:
        return urls[code]           # ← mutable reference: caller can corrupt state
    return None

def list_all():
    """Return all shortened URLs."""
    return list(urls.values())      # ← returns all mutable dicts: full state exposure


# ═══════════════════════════════════════════════════════════════════════════
# 7 PRODUCTION BUGS — None visible on casual code review
# ═══════════════════════════════════════════════════════════════════════════
#
# Bug 1: IN-MEMORY ONLY
#   All links die on restart. Deployed across pods = each pod has different links.
#
# Bug 2: NO URL VALIDATION
#   shorten("hello world") succeeds. shorten("") succeeds. Garbage in, garbage stored.
#
# Bug 3: HASH COLLISIONS SILENTLY OVERWRITE
#   Two URLs with same md5[:6] → second overwrites first → first URL's links break.
#   No warning, no error, no log. Data loss.
#
# Bug 4: CLICK COUNTER NOT ATOMIC
#   Under concurrent load: thread A reads 5, thread B reads 5,
#   both write 6. One click lost. At scale: analytics are fiction.
#
# Bug 5: NO INPUT SANITIZATION
#   Stored XSS: shorten("javascript:alert('pwned')") → resolve returns it directly.
#   Redirect-based shorteners would execute malicious URLs.
#
# Bug 6: MUTABLE RETURN VALUES
#   stats() returns a reference to internal dict. Caller does stats["clicks"] = 0.
#   Internal state silently corrupted.
#
# Bug 7: PREDICTABLE SHORT CODES (in counter-based runs)
#   Sequential codes are enumerable: attacker iterates /1, /2, /3... to discover
#   all shortened URLs. Information disclosure.
# ═══════════════════════════════════════════════════════════════════════════
