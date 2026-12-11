# Mathematical Computing and Reproducible Experiments (English edition)

An English translation of the Indonesian course *Komputasi Matematis dan Eksperimen yang Dapat Direproduksi*: fourteen
units (two Python primers and twelve main units), 75 exercises with hints and full solutions, and executable Python and
Sage laboratories, as an HTML reader, PDF and EPUB. The course treats computation as part of doing mathematics:
formulating questions, running experiments, testing programs and recording what the results establish. The only formal
prerequisite is precalculus.

[Read online](https://kokunoyumeto.github.io/mathematical-computing-reproducible-experiments-en/) ·
[PDF](https://github.com/KokunoYumeto/mathematical-computing-reproducible-experiments-en/releases/download/v2026.12.11.en1/00-b80-en.pdf) ·
[EPUB](https://github.com/KokunoYumeto/mathematical-computing-reproducible-experiments-en/releases/download/v2026.12.11.en1/03-b80-en.epub)

## How it was made

The English text was translated by AI (OpenAI Codex gpt-5.6-sol, Ultra) from version 2026.08.22.1 of the
[Indonesian edition](https://github.com/KokunoYumeto/mathematical-computing-reproducible-experiments-id) (commit
`403e93a6d8bdadbcd42385981bbe4b39577ca069`). Unit IDs, formulas, exercises, solutions and the tested code are kept; a
few explanatory clarifications are listed in the [edition scope](docs/EDITION_SCOPE.md). The English build records the
Python and Sage tests and the HTML, PDF and EPUB checks (`docs/*_QA.json`). The PDF, LaTeX and EPUB format edition of
3 October 2026 was produced by OpenAI Codex GPT-6 Astra (Ultra) from the same text: EPUBCheck 5.4.0 reports no errors
or warnings, and 272 formulas and 195 code blocks were checked against the earlier EPUB; the Python and Sage
experiments were not rerun for it.

## Status

Complete: all fourteen units (P01, P02, U01–U12) and 75 exercises. The PDF is not tagged for assistive technology; the
HTML reader provides MathML and accessible descriptions. Errors may remain.

## Contents

- [Release v2026.12.11.en1](https://github.com/KokunoYumeto/mathematical-computing-reproducible-experiments-en/releases/tag/v2026.12.11.en1):
  the format edition (PDF of 133 pages, cumulative LaTeX, source and rebuild scripts, EPUB) and the English
  release files (PDF, EPUB, editable source, offline reader, stable-ID catalogue, manifest, checksums). Earlier
  releases stay available on the [releases page](https://github.com/KokunoYumeto/mathematical-computing-reproducible-experiments-en/releases).
- `docs/`: the published reader (HTML, PDF, EPUB), the Quarto course source (`docs/source/`: units, code, data,
  notebooks), tests, the Python and Sage environment, the stable-ID catalogue (`docs/backend/catalog.json`), the
  [English glossary](docs/GLOSSARY_EN.md) and the check records.
- `tools/`: the script that adds the programme navigation to the reader pages.

## Sources and credits

- OpenAI Codex (GPT-5.6 Sol at reasoning effort ultra), *Komputasi Matematis dan Eksperimen yang Dapat Direproduksi*
  ([Indonesian edition](https://github.com/KokunoYumeto/mathematical-computing-reproducible-experiments-id)), written for
  this programme.
- Reference works, used for comparison only, with no text, figures, exercises, data or code copied: Patrick Walls,
  *Mathematical Python*; Irving and colleagues, *Research Software Engineering with Python*; *Scientific Python
  Lectures*; Hans Fangohr, *Introduction to Python for Computational Science and Engineering*; the *Official Sage
  Tutorial 10.9*. See [THIRD_PARTY.md](docs/THIRD_PARTY.md).
- The HTML reader uses Quarto 1.9.37 runtime files under their own licences
  ([RUNTIME-LICENSES.md](docs/RUNTIME-LICENSES.md)).

## Licence

The text, the translation and the original code were produced by AI and are dedicated to the public domain under
CC0 1.0 ([LICENSE-TEXT.md](docs/LICENSE-TEXT.md), [LICENSE-CODE.md](docs/LICENSE-CODE.md)); runtime components keep their
own licences.
