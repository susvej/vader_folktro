"""Story 3.10 full run: every Swedish saying except the January ones, round-two prompt.

    uv run python tools/modern-swedish/full.py [limit]

Writes full-input.jsonl and full-gemini.jsonl in research/modern-swedish/. Replies are cached
as in pilot.py, so a rerun sends only what is missing. A batch whose reply cannot be read, or
lacks sayings, is asked again in halves.
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor

from pilot import BATCH, ITEM, OUT, PROMPT2, read, reply, sayings, write

WORKERS = 6


def request(batch):
    item = json.loads(json.dumps(ITEM))
    item["properties"]["words"]["items"]["properties"]["kind"]["enum"].append("form")
    lines = "\n".join(json.dumps(
        {"i": n} | {k: v for k, v in s.items() if k not in ("id", "lang")}, ensure_ascii=False)
        for n, s in enumerate(batch))
    return {"systemInstruction": {"parts": [{"text": PROMPT2}]},
            "contents": [{"role": "user", "parts": [{"text": lines}]}],
            "generationConfig": {"responseMimeType": "application/json",
                                 "responseJsonSchema": {"type": "array", "items": item},
                                 "thinkingConfig": {"thinkingLevel": "medium"}}}


def ask(batch):
    """(rows, [usage]) for ``batch``."""
    data = reply(request(batch))
    usage = [data.get("usageMetadata", {})]
    try:
        parts = data["candidates"][0]["content"]["parts"]
        answer = {a["i"]: a for a in json.loads("".join(p.get("text", "") for p in parts if not p.get("thought")))}
    except (KeyError, IndexError, ValueError):
        answer = {}
    rows = [{"id": s["id"]} | {k: v for k, v in answer[n].items() if k != "i"}
            for n, s in enumerate(batch) if n in answer]
    missing = [s for n, s in enumerate(batch) if n not in answer]
    if missing and len(batch) > 1:
        half = (len(missing) + 1) // 2
        for part in (missing[:half], missing[half:]):
            if part:
                more, spent = ask(part)
                rows += more
                usage += spent
    return rows, usage


def main(limit=None):
    january = {r["id"] for r in read(OUT / "january-input.jsonl")}
    items = [{k: v for k, v in s.items() if k not in ("kinds", "test", "native")}
             for _, s in sorted(sayings().items()) if s["native"] and s["id"] not in january]
    write(OUT / "full-input.jsonl", items)
    items = items[:limit]
    batches = [items[n:n + BATCH] for n in range(0, len(items), BATCH)]
    rows, tokens = [], {"promptTokenCount": 0, "candidatesTokenCount": 0, "thoughtsTokenCount": 0}
    with ThreadPoolExecutor(WORKERS) as pool:
        for n, (answered, usage) in enumerate(pool.map(ask, batches), 1):
            rows += answered
            for u in usage:
                for key in tokens:
                    tokens[key] += u.get(key, 0)
            if n % 20 == 0:
                print(f"{n} of {len(batches)} batches", flush=True)
    write(OUT / "full-gemini.jsonl", sorted(rows, key=lambda r: r["id"]))
    print(f"{len(rows)} of {len(items)} answered; tokens {tokens}")


if __name__ == "__main__":
    main(*map(int, sys.argv[1:]))
