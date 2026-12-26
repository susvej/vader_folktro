# /// script
# requires-python = ">=3.12"
# dependencies = ["httpx"]
# ///
"""Trial: can a local Ollama model extract weather sayings as well as the stored Claude extraction?
Usage: uv run extract_trial.py <repo_root> <model> <out_jsonl>"""
import json, re, sys, time, glob, difflib
from pathlib import Path
import httpx

root, model, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
cv = root / "_bmad-output/initiative-vaderlore-och-historia/research/content-volume"
brief = (cv / "brief.md").read_text(encoding="utf8")
contract = brief[brief.index("### What counts as a weather saying"):brief.index("### One row per attestation")]

text = (root / "corpus/strom-1926/strom-1926.text.txt").read_text(encoding="utf8")
pages = {int(m.group(1)): m for m in re.finditer(r"^=== page (\d+)", text, re.M)}
nums = sorted(pages)
def page_text(n):
    i = nums.index(n); s = pages[n].end()
    e = pages[nums[i + 1]].start() if i + 1 < len(nums) else len(text)
    return text[s:e]

gold = [json.loads(l) for f in glob.glob(str(cv / "digests/extract-strom-1926*.jsonl")) for l in open(f, encoding="utf8")]
gold_pages = sorted({r["page"] for r in gold})
test_pages = gold_pages + [100, 200, 260, 280, 330]

P = ("You extract weather sayings from one page of an old Swedish book (OCR text, may be garbled or two-column).\n"
     + contract +
     '\nReturn JSON {"sayings": [{"text": "<exactly as in the source>", "figurative": true|false}]}. '
     'Return {"sayings": []} if the page has none.\n\nPAGE TEXT:\n')

found, t0 = [], time.time()
with httpx.Client(timeout=900) as c:
    for n in test_pages:
        r = c.post("http://localhost:11434/api/generate", json={
            "model": model, "stream": False, "format": "json", "think": False,
            "options": {"num_ctx": 8192, "temperature": 0}, "prompt": P + page_text(n)}).json()
        try:
            ss = json.loads(r["response"]).get("sayings", [])
        except Exception:
            ss = []; print(f"page {n}: bad JSON")
        for s in ss:
            if isinstance(s, dict) and s.get("text"):
                found.append({"page": n, **s})
        print(f"page {n}: {len(ss)} found ({time.time()-t0:.0f}s)", flush=True)
secs = time.time() - t0

norm = lambda s: re.sub(r"[^a-zåäöéü ]", "", s.lower().replace("w", "v")).strip()
def match(a, b):
    a, b = norm(a), norm(b)
    return a and b and (a in b or b in a or difflib.SequenceMatcher(None, a, b).ratio() > 0.7)

hit = [g for g in gold if any(f["page"] == g["page"] and match(f["text"], g["text"]) for f in found)]
extra = [f for f in found if not any(g["page"] == f["page"] and match(f["text"], g["text"]) for g in gold)]
print(f"\nMODEL {model}: {secs:.0f}s for {len(test_pages)} pages")
print(f"recall: {len(hit)}/{len(gold)} stored sayings found")
print(f"extra (not in stored extraction): {len(extra)}, of which on the 5 no-saying pages: "
      f"{sum(1 for f in extra if f['page'] in (100,200,260,280,330))}")
with open(out, "w", encoding="utf8") as f:
    json.dump({"missed": [g["text"] for g in gold if g not in hit], "extra": extra}, f, ensure_ascii=False, indent=1)
