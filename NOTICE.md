# NOTICE

## paper-deck-reveal

Copyright 2026 Bo (O0000-code)

Licensed under the Apache License, Version 2.0 (the "License"); you may
not use this file except in compliance with the License. You may obtain
a copy of the License at:

  <http://www.apache.org/licenses/LICENSE-2.0>

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.

---

## Vendored Assets

This project redistributes third-party assets so
that every deck it produces plays back fully offline. Per Apache License
2.0 §4.b, modifications are documented and the original license,
copyright, and attribution notices are preserved alongside each asset.

### reveal.js 5.2.0 (MIT License)

The presentation runtime under `assets/reveal/` is the official
reveal.js 5.2.0 distribution, slimmed for this Skill: the stock themes
(`dist/theme/`), the source maps (`dist/*.map`), and the ESM build
(`dist/reveal.esm.js`) are removed, and the trailing source-map
reference comment is dropped from `dist/reveal.js`. The retained files
(`dist/reset.css`, `dist/reveal.css`, `dist/reveal.js`, and the
speaker-notes plugin under `plugin/notes/`) are otherwise unmodified.
The full distribution is available from the upstream repository.

| | |
|---|---|
| **Project** | reveal.js |
| **Repository** | <https://github.com/hakimel/reveal.js> |
| **License** | MIT |
| **License copy** | [`assets/reveal/LICENSE`](assets/reveal/LICENSE) |
| **Vendored version** | 5.2.0 (official dist build, slimmed as documented above) |

### Font families (SIL Open Font License 1.1)

The following fonts ship as woff2 files so decks render offline with
zero CDN requests. Each font directory carries the upstream copyright
notice and the full OFL 1.1 text. IBM Plex carries the Reserved Font
Name "Plex" (IBM Corp.); the bundled files are woff2 subsets with
glyph designs unmodified.

| Family | Version | Repository | License copy |
|---|---|---|---|
| Geist and Geist Mono | Variable | <https://github.com/vercel/geist-font> | [Geist-OFL.txt](assets/fonts/Geist-OFL.txt) |
| Inter | 3.019 | <https://github.com/rsms/inter> | [`assets/fonts/LICENSE-Inter.txt`](assets/fonts/LICENSE-Inter.txt) |
| Fraunces | 1.000 | <https://github.com/undercasetype/Fraunces> | [`assets/fonts/LICENSE-Fraunces.txt`](assets/fonts/LICENSE-Fraunces.txt) |
| IBM Plex Sans / IBM Plex Mono | 3.201 / 2.3 | <https://github.com/IBM/plex> | [`assets/worldviews/fonts/LICENSE-IBMPlex.txt`](assets/worldviews/fonts/LICENSE-IBMPlex.txt) |
| Spectral | 2.005 | <https://github.com/productiontype/Spectral> | [`assets/worldviews/fonts/LICENSE-Spectral.txt`](assets/worldviews/fonts/LICENSE-Spectral.txt) |

---

### Additional components

The icon set includes Lucide and Feather-derived assets. Plotter, NumberFlow,
DeckCharts and their dependencies carry their own notices. GSAP and SplitText
ship under the [GSAP Standard License](assets/vendor/GSAP-LICENSE.md).

See [`THIRD_PARTY.md`](THIRD_PARTY.md) for the full component table with
bundled-content details.
