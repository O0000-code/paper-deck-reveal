# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.9.8] - 2026-12-17

Public update from 1.2.0. This entry covers the changes developed through 1.9.8.

- Use white opening and closing slides, Geist and Geist Mono, a neutral component system and 30 layout templates.
- Include a fictional [motion gallery](assets/motion_gallery/README.md), keyboard-driven tabs, stepwise diagrams, offline charts and synchronized presenter previews.
- Add a claims ledger, short and full speaker-note templates, an optional presenter profile template, timing checks and in-window notes editing. Personal profiles and rehearsal materials stay local.
- Add checks for wording, attribution, typography, layout, motion and interaction state. The runtime test now assembles its own fixture from the shipped assets.
- Include PDF export and a packaging helper that skips unused vendor code. The PDF captures the initial state of each slide.
- Update the example fixture to retain selection focus, identify layout families and leave room for footnotes. The hosted historical demo keeps its own files.

## [1.2.0] - 2026-09-14

### Changed

- **Cover** — new default archetype "framed text block" (`.cover`): two hairlines
  (120px from top/bottom edges) enclose only the title group; the kicker sits above
  the top rule and the citation / presenter line below the bottom rule, fully mirrored;
  a single left axis shared with inner pages (104px); red only on kicker + short rule;
  title Fraunces 400 / 60px, auto-centred between the rules for 1–3 lines; the hook
  lives in `.cv-sub` as near-black `<b>` keywords. The previous stacked cover is kept as
  `.cover.cover-stack` (hook variant `.cover-hook` on top of it). Ported from the
  author's Claude Design refinement (2026-06-30, "C′ framed · revised"), with the
  canvas-local 112px axis normalised to the deck's 104px and the short rule to 44×2.
- **Content-page title** — `h2.t2` "red head word · grey dot · near-black subtitle"
  is now the default for every content page (`study-h2` remains as an alias). The
  `design_system` Don't entry "coloured titles" is narrowed to "whole-sentence coloured
  titles"; only the head word takes the accent.
- **Metadata page** — `.content.fill-y` + `.info-list` becomes an evenly distributed
  ledger: rows share the slide height, inline grey notes via `.sub`; label one step
  smaller than the value; at most one `.warm` per page.

### Added

- `section_templates.html` sub-layouts **M · AUTHORS-2COL** (author page default:
  two columns, name → topic → affiliation·position + role, red only on the corresponding
  author), **N · DEF-NEQ** (definition band + single "≠" pair; the paper's own concept
  card uses white + 3px red top rule `.is-this`), **O · RQ-TRAJECTORY** (question band →
  prediction sketch SVG with mandatory "预测示意 · 非数据" tag → two-column footnote).
- Generic `.focus-topline` — the only vetted "second focus" device when a page already
  carries its one pink band.
- `design_spec` §1A.5 / §4 / §7, `creative_stance` §3 archetype menu (cover ①②③,
  research-question page, author page), `page_types_and_layout` §2/§3,
  `paper_decomposition` §6.1/§6.2 (author page two tiers; positions never inferred),
  `design_system` (display tier for the cover; leaf-only sizing rule for nested tokens).

### Not synced (deliberately)

- The refined export's truncated Title-Case cover title, the italic emphasis on one
  title word, and the removal of English term annotations on the concept page were
  inherited from a pre-2026-06-26-14:21 snapshot, not design decisions; the skill keeps
  its full-exact-title and English-annotation rules.

## [1.1.0] - 2026-07-21

### Added

- **`deck-craft`** — the pptx-track sibling skill, folded into the repo at
  [`deck-craft/`](deck-craft/). Same design philosophy and pipeline as
  `paper-deck-reveal`, different medium: it turns source material into a
  projection-ready, content-dense `.pptx` report deck (python-pptx), where
  `paper-deck-reveal` produces interactive, offline HTML. It is a self-contained
  skill (its own `SKILL.md`, `LICENSE.txt`, scripts, and references), installable
  on its own with `npx skills add https://github.com/O0000-code/paper-deck-reveal/tree/main/deck-craft`
  or bundled with a full `git clone`. Cleaned of private-environment coupling for
  public release: no `~/.claude/rules/` references, `practical-ui` softened to an
  optional runtime pointer (its copyrighted content is never bundled), and
  `humanizer-zh` handled as op7418's public MIT skill installed on demand.

### Changed

- `SKILL.md` routing now distinguishes three targets: interactive offline HTML →
  `paper-deck-reveal`; a content-dense `.pptx` report → `deck-craft`; a light
  one-off `.pptx` → the public `pptx` skill. `README.md` / `README.zh.md` gain a
  non-narrated "Also in this repo" note for `deck-craft`.

## [1.0.2] - 2026-07-20

### Changed

- `humanizer-zh` is now handled as an **on-demand dependency**. When the speaker-notes
  de-AI sweep needs it and it is not installed, the running agent installs it itself from
  its public repository (`npx skills add op7418/Humanizer-zh`, or `git clone`), then uses
  it. It is not bundled; if installation is impossible (offline/sandbox) the sweep degrades
  to `scripts/check_notes_voice.py`, which keeps the two hard taboos mandatory.

### Fixed

- Corrected the provenance of `humanizer-zh`: it is [op7418](https://github.com/op7418/Humanizer-zh)'s
  public **MIT** skill (chain: blader/humanizer © Siqi Chen → op7418 → hardikpandya/stop-slop),
  not an author-private, unpublished skill. `academic-voice-zh` remains the author's own and
  genuinely pending. `README.md`, `README.zh.md`, `docs/DEPENDENCY-MATRIX.md`, and
  `references/speaker_notes_method.md` were updated to reflect this and to preserve the
  attribution chain. This repository is only a *user* of humanizer-zh.

## [1.0.1] - 2026-07-17

### Fixed

- Install path table named the wrong skills directory for three of four agents
  (Goose, Roo, Cursor) and mislabelled Codex's current path as legacy. Every
  wrong path was a legal directory, so following the table installed the skill
  where the agent would never read it — without an error. Corrected against the
  `npx skills` agent table.
- `THIRD_PARTY.md` linked to `examples/` and `docs/` relatively; inside an
  installed bundle `.skillignore` has removed both, leaving a dead link to the
  document that discharges the demo's CC-BY attribution. Now links out
  absolutely and states that the demo is repository-only.
- Demo deck slide 13: the measurement callout overflowed its grid cell 33px into
  the bottom safe area on every machine, and past the slide edge on runners
  whose text metrics wrap it one line further (caught by CI on macOS). Copy
  tightened per the design system's own rule — trim the copy, never touch the
  edge.

## [1.0.0] - 2026-07-17

First public release. The Skill was developed and validated on two real
paper-to-deck cases, then generalized and re-engineered for open source.

### Added

- Genre front-gate: a routing step before paper decomposition that
  classifies the paper's genre (empirical, theoretical, review, methods,
  position) and loads the matching skeleton — four new Markdown templates
  (`assets/md_templates/theoretical.md`, `review.md`, `methods.md`,
  `position.md`) join the existing empirical ones, with per-genre
  invariant annotations and a critical-appraisal page type.
- Accent preset system: `references/accent_presets.md` (eight curated
  presets, an institution lookup table with evidence grades, and a
  perceptual admission band) plus the runnable `scripts/accent_tools.py`
  (derive the three accent slots from any hex, validate against the band,
  or project an out-of-band color back in).
- Direct Markdown entry: a second pipeline entrance for users who already
  have per-page Markdown or non-paper material — skip decomposition and
  go straight to assembly (`references/pipeline.md` section 0.5).
- Cross-platform CJK font fallbacks: "Microsoft YaHei" and
  "Noto Sans CJK SC" now follow "PingFang SC" in every Chinese font
  stack, so decks degrade gracefully on Windows and Linux.
- Licensing and provenance files: Apache-2.0 `LICENSE.txt`, `NOTICE.md`,
  `THIRD_PARTY.md`, and per-directory license copies for reveal.js and
  all four bundled font families.

### Changed

- Worldview subsystem is marked experimental: the default quiet-luxury
  look remains the stable path; alternate worldviews (the W3 dossier) are
  opt-in via a single appearance decision point in the pipeline.
- Dependency decoupling: the Skill now runs standalone. Required
  references to private skills, rules, and absolute local paths were
  inlined or made conditional; optional external tools are linked with
  their license terms noted instead of being bundled.
- Slimmed the vendored reveal.js 5.2.0 distribution: stock themes, source
  maps, and the ESM build are removed (none were referenced); the kept
  runtime is unmodified. See `THIRD_PARTY.md` for how to fetch the full
  upstream distribution.
