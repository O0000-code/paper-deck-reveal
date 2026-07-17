# Third-Party Acknowledgments

paper-deck-reveal bundles a small set of third-party assets so that every
deck it produces plays back offline — double-click the HTML, zero network
requests. This document lists each bundled component, its license, its
upstream source, and where the full license text lives in this repository.

Every component below is vendored (committed to this repository) and
therefore redistributed; each entry keeps its original license text
alongside the bundled files.

The table covers the **skill bundle** — the files a `npx skills add` or a copy into
`~/.claude/skills/` actually installs. Nothing else in the bundle carries third-party material.

The repository additionally ships a demo deck (`examples/cwiek-2022-bouba-kiki/`, published at
`docs/`) which redistributes the figures of a CC-BY 4.0 research article. That material is
**not part of the skill bundle** — `.skillignore` keeps both directories out of it — and is
accounted for separately, with full attribution, in the deck's own `CREDITS.md`. If you are
reading this inside an installed skill, those paths are in the repository, not next to you:
<https://github.com/O0000-code/paper-deck-reveal>.

---

## Bundled components

| Component | Version | License | Upstream | Bundled content |
|---|---|:---:|---|---|
| **reveal.js** | 5.2.0 | MIT | <https://github.com/hakimel/reveal.js> | Slimmed official dist under `assets/reveal/`: `dist/reset.css`, `dist/reveal.css`, `dist/reveal.js`, speaker-notes plugin (`plugin/notes/`). Stock themes, source maps, and the ESM build are removed — fetch the full distribution from upstream if you need them. License copy: [`assets/reveal/LICENSE`](assets/reveal/LICENSE) |
| **Inter** | 3.019 | SIL OFL 1.1 | <https://github.com/rsms/inter> | woff2, latin subset, weights 400/500/600/700 plus italic 400, under `assets/fonts/`. License copy: [`assets/fonts/LICENSE-Inter.txt`](assets/fonts/LICENSE-Inter.txt) |
| **Fraunces** | 1.000 | SIL OFL 1.1 | <https://github.com/undercasetype/Fraunces> | woff2, latin subset, weights 400/500/600 plus italic 400, under `assets/fonts/`. License copy: [`assets/fonts/LICENSE-Fraunces.txt`](assets/fonts/LICENSE-Fraunces.txt) |
| **IBM Plex Sans / IBM Plex Mono** | 3.201 / 2.3 | SIL OFL 1.1 | <https://github.com/IBM/plex> | woff2 subsets under `assets/worldviews/fonts/`: Plex Sans variable (weights 100-700) plus italic 400; Plex Mono 400/500 plus italic 400. Reserved Font Name "Plex" (IBM Corp.); glyph designs unmodified — subsetting and format conversion only. License copy: [`assets/worldviews/fonts/LICENSE-IBMPlex.txt`](assets/worldviews/fonts/LICENSE-IBMPlex.txt) |
| **Spectral** | 2.005 | SIL OFL 1.1 | <https://github.com/productiontype/Spectral> | woff2, weights 300/400/500/600 plus italics 400/500/600, under `assets/worldviews/fonts/`. License copy: [`assets/worldviews/fonts/LICENSE-Spectral.txt`](assets/worldviews/fonts/LICENSE-Spectral.txt) |

## Runtime dependencies (not redistributed)

Playwright (render QA) and Pillow (figure tooling) are installed by the
user via npm and pip respectively; they are not part of this repository,
and each is governed by its own license from its package registry.

---

The fonts are redistributed under the SIL Open Font License 1.1, which
permits bundling with software provided each copy carries the copyright
notice and license text (OFL §2). Documents rendered with these fonts —
including the decks this Skill produces — are not themselves subject to
the OFL.
