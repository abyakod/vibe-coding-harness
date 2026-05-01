# Diagrams

This directory contains the 5 diagrams referenced in the Medium article.

> **[Vibe Coding is 10% Prompting, 90% Harness Engineering](../../new-Medium_article.md)**

---

## Diagram List

### 1. `vibe-coding-tool-landscape.svg`
**Tool Landscape 2026 — All 6 Tools Compared**

A comparative chart of the 6 major AI coding tools (Cursor, Claude Code, Windsurf, GitHub Copilot, VS Code, Google Antigravity) showing: tool type, context file name, context window size, pricing, and best-fit use case.

*Referenced in article: "First: Pick Your Weapon" section*

---

### 2. `vibe-coding-seven-bugs.svg`
**Seven Production Bugs From One Freehand Prompt**

A severity chart showing the 7 bugs in `demo_app/chaos/app.py`, grouped by severity (Critical / High / Medium) with consequence for each. Annotated directly on the code.

*Referenced in article: "The Production Reality Check" section*

---

### 3. `vibe-coding-harness-stack.svg`
**The Harness Stack — What the 90% Looks Like**

A visual showing the complete harness engineering workflow: context_spec.md → test_harness.py (written first) → structured prompt → AI generates → harness runs → LLM judge → human gate → ship. Emphasises that the 4 seconds of AI generation is surrounded by 85 minutes of harness work.

*Referenced in article: "The Harness Stack — What the 90% Looks Like" section*

---

### 4. `vibe-coding-harness-layers.svg`
**The 4-Layer Harness Structure**

A layered diagram showing Layer 1 (Smoke) → Layer 2 (Edge Cases) → Layer 3 (Contracts) → Layer 4 (Acceptance), with descriptions of what each layer validates and which section of `context_spec.md` it derives from.

```
Layer 4: Acceptance Tests  ← spec success metrics
Layer 3: Contract Tests    ← API shape, data model, return types
Layer 2: Edge Case Tests   ← every edge case in the spec, no exceptions
Layer 1: Smoke Tests       ← does it import? does it instantiate?
         ─────────────────────────────────────────────────────
         Run bottom-up. Fail fast. Fail loudly.
```

*Referenced in article: BKM #3 — Harness Engineering section*

---

### 5. `vibe-coding-workflow.svg`
**The 85-Minute Workflow Timeline**

A horizontal timeline showing the full 85-minute engineering workflow:
- 9:00am — Write context_spec.md (15 min)
- 9:15am — Load context pack (5 min)
- 9:20am — Write harness (30 min) ← **most valuable time**
- 9:50am — Structured prompt (4 min)
- 9:54am — AI generates + run harness (2 min)
- 9:56am — Run LLM-as-Judge (4 min)
- 10:00am — Update CLAUDE.md + tech-debt (5 min)
- 10:05am — Open PR (5 min)

Highlights the 4-second generation step vs the 64 minutes of surrounding craft.

*Referenced in article: "A Day in the Life" section*

---

## Status

SVG files are planned for a future release. The descriptions above contain enough detail to recreate each diagram with any vector drawing tool (Figma, Excalidraw, etc.) or AI image generation.

To contribute a diagram, open a PR with the SVG file named exactly as listed above.
