Finish story 3.10 for the other Swedish sayings, in the Väderfolktro repository.

Read first: CLAUDE.md, plan.md in this folder (the last section has the latest results), the ticket
story-old-swedish-sayings-are-findable-in-modern-swedish.md, and data/prompt-3-10.md for the rules on
content, checks and shipping. Work on a new branch from an up-to-date main.

Done and on main: the 31 sayings of January 2027 (`graph/modern/january-2027.ttl`, approved by the
owner), the properties, shapes, saying page, Dagens ordspråk and search. Do not redo them.

To do, as agreed: the split, with the round-two prompt.

1. Extend `tools/modern-swedish/pilot.py` (`gemini2`) to every Swedish saying in `graph/sayings/sv/`
   except the January ids, with cached replies. Estimated about 13 USD from 2027-01-01.
2. Claude writes explanations only for the flagged sayings, in batches, from compact input files.
3. Check at least 150 results, heavy on dialect and pre-1800 wording (all round-two errors were
   there). Gemini's unsure flags are always false, so do not rely on them. Run `pilot.py check`.
4. Watch for misleading word lines ("väder" given as an older word for "luft", "på" for "kvar").
5. Leave out doubtful parts and list them for the owner. Write `graph/modern/` as `to_graph.py` does.
6. Verify and ask before merging to main.
