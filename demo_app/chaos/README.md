# Chaos Build — What Naive Vibe Coding Produces

This is the `chaos/` build of the **URL Shortener**.
We asked an AI to build a URL shortener **3 separate times** with 3 different
freehand prompts — no spec, no context pack, no harness.

Each run produced **different code** with **different bugs**.

---

## The 3 Prompts Used

| Run | Prompt | Code Generation Approach | Unique Bugs |
|-----|--------|-------------------------|-------------|
| 1 | "build me a URL shortener in Python" | Random string codes | No collision check, no validation |
| 2 | "write a URL shortener with click tracking" | MD5 hash[:6] | Hash collisions silently overwrite |
| 3 | "create a link shortener, return short codes" | Global counter | Predictable codes, enumerable |

**3 runs. 3 architectures. 3 different bug profiles. Zero consistency.**

---

## The 7 Bugs (Composited From All Runs)

| # | Bug | Consequence |
|---|-----|-------------|
| 1 | No persistence | All links die on restart |
| 2 | No URL validation | `shorten("")` succeeds |
| 3 | Hash collisions overwrite | First URL's links silently break |
| 4 | Click counter not atomic | Analytics are fiction under load |
| 5 | No input sanitization | Stored XSS via malicious URLs |
| 6 | Mutable return values | Callers corrupt internal state |
| 7 | Predictable codes | Attackers enumerate all URLs |

---

## Why This Matters

None of these bugs are visible on a casual read. The code is clean and well-named.
Every run produced working demos. Every run had different bugs.

**This is the consistency problem.** Without a spec and harness, every AI session
is a fresh roll of the dice. You get correct-looking code with random failure modes.

See `../engineered/` for the same feature, same AI, but with spec + harness + skills applied.
Same correct result every time.
