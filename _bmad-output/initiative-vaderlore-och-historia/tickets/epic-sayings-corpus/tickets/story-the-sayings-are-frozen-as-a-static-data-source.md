---
id: 7
type: story
title: "The sayings are frozen as a static data source"
parent: epic-sayings-corpus
covers: [NFR-DUR-01]
okrs: []
invariants: [INV-4, INV-6]
context: [_bmad-output/initiative-vaderlore-och-historia/tickets/epic-sayings-corpus/tickets/story-undated-sayings-are-grouped-into-motifs-across-languages-plan.md]
after: [3, 5, "4.5", 8]
refined: true
hitl: true
risk: medium
---

# The sayings are frozen as a static data source

## Description

Today `vaderlore-import` generates the saying files, the motif file and many source files from saved AI results, and overwrites anything changed in them by hand. The AI work behind those results (translation, sorting, grouping) is expensive and gives a different answer each time. When the sayings are settled, this story makes `graph/` the original: nothing can regenerate it, corrections are made directly in its files, and every saying with its metadata can also be read from one simple file.

## Requirements

- **NFR-DUR-01 — Graph is the original:** The files in `graph/` shall be the only master of the sayings, their translations, attestations, sources, motifs and verdicts; the site and every export are made from them.
- **NFR-DUR-01 — No overwriting:** IF someone runs `vaderlore-import`, `vaderlore-import-verdicts` or the grouping script after the freeze, THEN it shall stop with a message and write nothing.
- **NFR-DUR-01 — Edits by hand:** WHEN a generated file is corrected by hand after the freeze, the correction shall stay, and no file header or test shall say that the file must not be edited.
- **NFR-DUR-01 — Fixed identifiers:** The repository shall hold a list of every saying and motif identifier; IF one disappears or changes, THEN a test shall fail and name it. A deliberate removal is recorded with its reason.
- **NFR-DUR-01 — Labels are free:** WHEN a motif's label is changed, its identifier shall stay the same.
- **NFR-DUR-01 — One simple file:** A command shall export one row per saying: identifier, original text, language, Swedish text, translator, attestations (source, year, place in the source), day, testability class, motifs with kind, verdicts and licence. The file is a CSV file in UTF-8 with a tab, not a comma, between the columns. It opens in Excel with å, ä and ö intact, and needs no project code to read.
- **NFR-DUR-01 — Safe text:** IF a text holds a tab or a line break, THEN the export shall replace it (a line break with ` / `), so that every saying stays on one line with the right number of columns. Commas and quotation marks stay as they are.
- **NFR-DUR-01 — Export matches:** The export shall be the same every time it is made from the same graph, and shall hold every saying.
- **NFR-DUR-01 — Marked version:** The frozen version shall have a git tag.
- **NFR-DUR-01 — Adding later:** The repository shall describe how to add new sayings after the freeze, so that only the new ones are translated and grouped.

## Invariants & Boundaries

- Binding invariants: `INV-4` (Swedish), `INV-6` (git is master)
- Must not change: the content of the graph. The freeze may change file headers, but no triple.
- Must not change: the inputs and saved AI results (`sayings.jsonl`, `digests/`, `imports/grouping/`) stay in git as a record of where the data came from.
- Non-goal: any new AI run. The story uses no paid calls.
- Non-goal: publishing the export on the site or elsewhere.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| Graph unchanged | The graph before and after the freeze | The same triples | Automated comparison |
| No overwriting | Each import command and the grouping script | Non-zero exit with a message; 0 files changed | Automated test |
| Edits by hand | A translation corrected directly in a saying file, then all tests and the site build | The tests pass, and the page shows the correction | Automated test and manual page check |
| Fixed identifiers | A saying file or a motif is deleted or renamed in a test copy | A test fails and names it | Automated test |
| Labels are free | A motif's label is changed in a test copy | The same identifier; the build check passes | Automated test |
| One simple file | The export | One row per saying in the graph, each with every field that the graph has for it | Automated count and comparison |
| Safe text | Sayings with commas, quotation marks, tabs or line breaks | One line each, with the same number of columns as the header | Automated test |
| Opens in Excel | The export, opened by the owner | Readable columns; å, ä and ö are right | Manual check |
| Export matches | The export made twice | Identical files | Automated comparison |
| Marked version | The git tag | It points to the freeze commit | `git show` |

Verify: Correct one translation directly in its saying file and build the site: the page shows the correction, and no command puts the old text back.

## References

- parent — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-sayings-corpus/epic-sayings-corpus.md, section Requirements
- initiative — _bmad-output/initiative-vaderlore-och-historia/initiative-vaderlore-och-historia.md, INV-6
- plan — _bmad-output/initiative-vaderlore-och-historia/tickets/epic-sayings-corpus/tickets/story-undated-sayings-are-grouped-into-motifs-across-languages-plan.md, the grouping, its cost and the owner's corrections

## Notes

- Decision (2026-12-26): The owner wants a static data source of sayings and their metadata at the end, since rebuilding this much data is expensive.
- Decision (2026-12-26): Until the freeze, the import stays. Corrections go into the digests or `imports/grouping/corrections-full.json`, never directly into generated files.
- Proposal (2026-12-26): The freeze comes after stories 3 and 4.5, in case they lead to more corrections. The owner can move it.
- Finding (2026-12-26): The import itself is free and gives identical files each time. The full grouping run cost about $14 on Gemini, and prices double on 2027-01-01.
- Finding (2026-12-26): New motif identifiers (`odat-…`) are made from their labels when the digest is written, so before the freeze a changed label gives a new identifier.
- Finding (2026-12-26): If the set of sayings changes, a new grouping run asks Gemini different questions, so the saved answers no longer apply and the run is paid for again.
- Finding (2026-12-26): `test_committed_files_match_the_importer` fails on any edit by hand, so it must be replaced in this story.
- Decision (2026-12-26): The export is one CSV file with a tab as separator, since the texts can hold commas. No Excel file.
