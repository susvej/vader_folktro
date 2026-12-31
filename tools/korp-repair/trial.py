"""The sorting trial: Gemini sorts the 50 sample sayings, compared with the hand labels.

    uv run python tools/korp-repair/trial.py

Reads sample.jsonl and labels.jsonl in research/korp-repair/ and writes trial-gemini.jsonl.
Replies are cached there as in tools/modern-swedish/pilot.py, so a rerun costs nothing.
"""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "modern-swedish"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import pilot  # noqa: E402
from sample import OUT  # noqa: E402

BATCH = 10
pilot.OUT = OUT  # the reply cache

PROMPT = """You check Swedish weather sayings taken from typed questionnaire answers (1926-1988) that
were machine-read. Each input line has the saying as we store it (text), the typed text before and
after it (before, after) and the sentence it was taken from (sentence). The reading made errors: stray
"_", digits and capitals inside words, joined words, odd punctuation, page numbers such as "010".
The text was also cut into sentences at every full stop, so a saying may have lost its end or start.

Give each saying one label, the first that applies:
"not": not a saying or belief about what weather means or will be (a farming practice, an explanation
of a natural phenomenon, a personal feeling, a story about something else). Use "not" only when you
are sure: a garbled saying, a sign from the moon, animals or plants, or a remark about what the weather
is usually like in a season or from a direction is still a saying.
"unreadable": too damaged to tell what it says.
"cut": part of the saying's condition or forecast is in before or after and missing from text.
"fix": complete, but has reading errors that should be corrected.
"ok": complete and readable. Old spelling and dialect are not errors.

corrected: for "cut" and "fix", the saying with reading errors corrected and, for "cut", the missing
words added from before or after. Change nothing else: keep old spelling, dialect and word order, add
no words that are not in the input. Write [?] after every word where you changed more than spacing,
punctuation or an obvious single wrong character. Empty otherwise.
Never add a day or date to corrected only to say which day "den dagen" or "denna dag" is. Instead:
day: when text speaks of a day it does not name and before names it, that day's name or date as
written there. Empty otherwise.
Answer one object per saying, same order."""

ITEM = {"type": "object", "properties": {
    "i": {"type": "integer"},
    "label": {"type": "string", "enum": ["not", "unreadable", "cut", "fix", "ok"]},
    "corrected": {"type": "string"},
    "day": {"type": "string"}}}
ITEM["required"] = ITEM["propertyOrdering"] = list(ITEM["properties"])


def ask(batch):
    lines = "\n".join(json.dumps({"i": s["n"], "text": s["text"], "before": s["before"][-400:],
                                  "after": s["after"][:400], "sentence": s["sentence"][:900]},
                                 ensure_ascii=False) for s in batch)
    data = pilot.reply({"systemInstruction": {"parts": [{"text": PROMPT}]},
                        "contents": [{"role": "user", "parts": [{"text": lines}]}],
                        "generationConfig": {"responseMimeType": "application/json",
                                             "responseJsonSchema": {"type": "array", "items": ITEM},
                                             "thinkingConfig": {"thinkingLevel": "medium"}}})
    parts = data["candidates"][0]["content"]["parts"]
    return (json.loads("".join(p.get("text", "") for p in parts if not p.get("thought"))),
            data.get("usageMetadata", {}))


def main():
    sample = pilot.read(OUT / "sample.jsonl")
    labels = {r["n"]: r["label"] for r in pilot.read(OUT / "labels.jsonl")}
    rows, tokens = [], Counter()
    for start in range(0, len(sample), BATCH):
        answer, usage = ask(sample[start:start + BATCH])
        rows += answer
        tokens.update({k: v for k, v in usage.items() if isinstance(v, int)})
    pilot.write(OUT / "trial2-gemini.jsonl", rows)
    got = {r["i"]: r for r in rows}
    print(f"{len(got)} of {len(sample)} answered; tokens {dict(tokens)}")
    print("exact label:", sum(got[n]["label"] == labels[n] for n in got))
    print("needs-work or not (ok against the rest):",
          sum((got[n]["label"] == "ok") == (labels[n] == "ok") for n in got))
    print("(mine, Gemini):", sorted(Counter((labels[n], got[n]["label"]) for n in got).items()))
    for s in sample:
        r = got[s["n"]]
        if r["label"] != labels[s["n"]] or r["corrected"]:
            print(f"\n[{s['n']}] mine={labels[s['n']]} gemini={r['label']}\n  WAS: {s['text'][:330]}")
            if r["corrected"]:
                print(f"  NEW: {r['corrected'][:420]}")


if __name__ == "__main__":
    main()
