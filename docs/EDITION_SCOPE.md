# English edition scope

This is the English-access adaptation of the original O002/B80 course,
*Mathematical Computing and Reproducible Experiments*. It preserves the
fourteen selected unit IDs (P01, P02, U01-U12), seventy-five exercises with
hints and full solutions, mathematical content, executable labs, and the
explicit prerequisite boundaries of the Indonesian edition.

The source edition is [version 2026.08.22.1](https://github.com/KokunoYumeto/mathematical-computing-reproducible-experiments-id/releases/tag/v2026.08.22.1).
The [source repository](https://github.com/KokunoYumeto/mathematical-computing-reproducible-experiments-id)
is identified at commit `403e93a6d8bdadbcd42385981bbe4b39577ca069`.
The input file hashes in `00_control/SOURCE_WITNESS.json` bind the selected
local source bytes. Original unit witnesses remain available for reproducible
translation-parity checks. The Indonesian edition is not replaced, rewritten,
or withdrawn by this English work.

No suitable existing English edition of this original course was found. Its
tested code/API layer is reused; its original learner prose, exercises,
laboratories, notebook guidance and teaching guidance are translated.
English-language reference works and official documentation remain references,
not incorporated donor expression. Do not infer endorsement by their authors.

Minor explanatory clarifications accompany the translation: tuple
snapshots are stable after construction but are not promised atomic under
concurrent mutation; NumPy elementwise equality differs from a single Boolean
array-equality check; minimality of the first composite in a finite search
requires checking earlier inputs; and `math.isfinite` does not itself detect
underflow to zero. Unit 8 distinguishes line coverage from branch coverage;
Unit 9 distinguishes a changed content hash from a byte count that can remain
unchanged. The mathematical values and learning scope are unchanged.
The P02 CSV lesson explicitly creates its sample input before reading it;
the inherited nonexistent input path is replaced by the companion's actual
generated CSV path.

The text, the translation and the original project code are dedicated to the
public domain under CC0 1.0. Runtime components keep their own licenses. See
`LICENSE-TEXT.md`, `LICENSE-CODE.md`, `THIRD_PARTY.md`, and `RUNTIME-LICENSES.md`.
Translated by AI: OpenAI Codex gpt-5.6-sol, Ultra.

English validation and publication are recorded independently; an Indonesian
receipt is not an English pass. The source validator protects IDs, formulas,
exercise/solution coverage and links. English build receipts record actual
Python/Sage tests and HTML/PDF/EPUB checks; separate visual receipts describe
inspection. The ordinary LuaLaTeX PDF is not claimed to be a tagged accessible
PDF. The semantic HTML reader offers MathML and accessible descriptions.
