# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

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
