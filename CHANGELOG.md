# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - unreleased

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
