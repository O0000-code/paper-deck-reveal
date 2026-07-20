# Dependency Matrix — How Open-Source Users Obtain Each Dependency

> **Scope.** This document is a **distribution-tier overlay** on the in-line dependency
> contracts inside `SKILL.md` and `references/` (e.g. `references/paper_correctness.md`
> Gate 4, `references/speaker_notes_method.md` §5, `references/render_qa.md`). Those
> in-line contracts are **Decisional** — they are authoritative for *when a dependency
> is called and exactly how the skill degrades when it is absent*, and they are
> self-contained (the skill runs without ever reading this file). This file answers
> only the one question they do not: **"As someone who cloned this repo, where do I
> GET each dependency, and what do I lose if I skip it?"** The "if missing" column
> here is a one-line pointer — the binding degrade behaviour lives in the referenced
> in-line contract, and is not restated.

---

## Distribution tiers (legend)

| Tier | Meaning |
|---|---|
| **Bundled** | Ships *inside* another in-repo component; no separate install — you already have it. |
| **Ships with this repo** | Included in this repository's tree; cloning the repo is the install. |
| **External link (required)** | The main chain needs it; obtain it separately from the linked public source. |
| **External link (optional)** | Enhances output; the skill runs without it via a built-in fallback. |
| **Pending** | Planned to be open-sourced by its author; not yet public. Use a contract-compatible substitute meanwhile. |
| **Not open-sourced** | Deliberately excluded from this repo (compliance/licensing). Obtain via a third party; the associated risk is externalized. |

This skill's own tooling (`scripts/render_qa.mjs`, `scripts/check_notes_voice.py`,
`scripts/stitch_panels.py`, `scripts/contact_sheet.py`, `scripts/acquire_stimuli.py`,
`scripts/extract_stimuli.py`, etc.) all **ships with this repo** and is not listed as
a dependency below; only its *runtime* requirements (Node/Playwright, Python/Pillow)
are. No current dependency sits in the Bundled or Not open-sourced tiers.

---

## Matrix

| Dependency | Distribution tier | How to obtain (link + install) | If missing → degrade (in-line contract) |
|---|---|---|---|
| **Node.js + Playwright (Chromium)** (drives `render_qa.mjs`, the render-QA gate) | **External (required — render-QA gate)** | `npm i playwright && npx playwright install chromium`, run **in the deck directory or its parent** — `render_qa.mjs` resolves playwright from the deck directory via `createRequire`, so installing at the repo root will fail. The Chromium binary is a ~150 MB network download. | Render-QA cannot run → the delivery gate stays **fail-closed**; "not installed" is never a reason to skip QA #1/#2 (`references/render_qa.md`, `references/pipeline.md` §3). |
| **Python 3 + Pillow** (figure/stimuli tooling) | **External (required — figure/stimuli tooling)** | `pip install Pillow` (shared by `stitch_panels.py`, `contact_sheet.py`, `acquire_stimuli.py`). | Panel stitching / contact-sheet triage / stimulus acquisition scripts unavailable; **do not fall back to ImageMagick** (its font config breaks on macOS — verified, load-bearing) → manual eyes-on audit per Gate 5 (`references/paper_correctness.md`). |
| **academic-ref-check** (Gate 4 citation-metadata DOI verification) | **External link (required)** — **noncommercial** | Clone `O0000-code/meta-analysis-skill`; the skill lives at `skills/academic-ref-check/`. License: PolyForm-Noncommercial-1.0.0 (code) + CC-BY-NC-SA-4.0 (docs) — the noncommercial restriction travels with it. It is deliberately **not bundled** into this repo. | Gate 4 fallback: MCP DOI lookup / manual per-reference verification; **the gate is non-skippable** (`references/paper_correctness.md` Gate 4). |
| **humanizer-zh** (write-after AI-tells sweep on speaker notes) | **External link (required)** — **auto-installed on demand** | op7418's public **MIT** skill (chain: blader/humanizer © Siqi Chen → [`op7418/Humanizer-zh`](https://github.com/op7418/Humanizer-zh) → hardikpandya/stop-slop). Not bundled; when the notes de-AI step needs it and it is absent, the running agent installs it — `npx skills add op7418/Humanizer-zh` (or `git clone https://github.com/op7418/Humanizer-zh` into the skills dir) — then uses it. Attribution chain preserved; this repo is only a user. | If install is impossible (offline/sandbox) → the sweep degrades to `scripts/check_notes_voice.py` (ships here, quota=0), which keeps the two hard taboos mandatory (`references/speaker_notes_method.md` §5). |
| **academic-voice-zh** (write-before writing-philosophy internalization) | **Pending** (author's own, not yet open-sourced) | No public source yet — it cannot be auto-installed. | Skipped; the write-time discipline falls back to `references/speaker_notes_method.md` §1–§4 plus the same hard taboos. |
| **firecrawl / MCP servers** (openalex, semantic-scholar, tavily/EXA) | **External (optional)** | Install per each provider's official instructions; all are enhancement paths. | DOI verification's main route is public HTTP (no API key); figure sourcing has its own fallback table (`references/paper_correctness.md`; `references/interactive_components.md` I-3a). |
| **Openverse API** (`api.openverse.org`) | **External network service (optional)** | Key-free public API; the default source for `acquire_stimuli.py`. Availability may change over time. | Fallback: FireCrawl scrape / an image-generation tool / user-supplied material (`references/interactive_components.md` I-3a). |

---

## Honest status notes

- **`humanizer-zh` is op7418's public MIT skill, not the author's** — this repo is only
  a user of it. It is not bundled; the Skill installs it on demand from op7418's repo when
  the notes de-AI step needs it (`npx skills add op7418/Humanizer-zh`, or `git clone`),
  preserving its attribution chain (blader/humanizer © Siqi Chen → op7418 → stop-slop). If
  install is impossible (offline/sandbox), the in-repo `check_notes_voice.py` hard taboos
  still apply.
- **`academic-voice-zh` is genuinely pending** — the author's own, not yet released, so it
  cannot be auto-installed. Until it is public, the write-before step relies on the writing
  discipline in `speaker_notes_method.md` §1–§4 plus the hard taboos.
- **`academic-ref-check` is deliberately not bundled** — this is a licensing decision,
  not an omission. Its noncommercial terms (PolyForm-NC-1.0.0 / CC-BY-NC-SA-4.0) are
  incompatible with vendoring into this repo; cloning it is a separate, explicit user
  action, and the noncommercial restriction is the user's to honor.
- **This file is repository-level documentation.** It is not part of the skill
  distribution package; the skill's runtime degrade contracts are fully self-contained
  in `SKILL.md` and `references/`.

---

*Authority: the in-line dependency contracts in `SKILL.md` and `references/`
(`references/paper_correctness.md` Gate 4, `references/speaker_notes_method.md` §5,
`references/render_qa.md`, `references/interactive_components.md` I-3a) are
**Decisional** for when a dependency is called and how the skill degrades without it.
This file is **Referential** for distribution tier only. On any conflict, the in-line
contract wins.*
