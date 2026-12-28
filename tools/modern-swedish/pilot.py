"""Story 3.10 pilot: modern Swedish, old-word list and explanation flags from Gemini.

    uv run python tools/modern-swedish/pilot.py select   pick the pilot sayings, write pilot-input.jsonl
    uv run python tools/modern-swedish/pilot.py gemini   send them to Gemini, write pilot-gemini.jsonl

Everything is kept in research/modern-swedish/. A raw reply is stored under a hash of its
request, so a rerun sends nothing and costs nothing. The API key is read from the Windows
user variable GEMINI_API_KEY and is never printed or saved.
"""
import hashlib
import json
import os
import random
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from rdflib import RDFS, URIRef
from rdflib.namespace import SKOS

from vaderlore.graph import load, vocab

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "_bmad-output" / "initiative-vaderlore-och-historia" / "research" / "modern-swedish"
MODEL = "gemini-3.8-flash"
API = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
BATCH = 25

PROMPT = """You help modern Swedish readers understand old Swedish weather sayings. Each input line is
one saying with what is known about it (day, date, year, source, topic, motif). Use that only to
understand the saying. Answer in Swedish, one object per saying, same order.

meaning: what the saying means, one sentence.
modern: the saying in modern, correctly spelled Swedish. Stay close to the original: keep every
content word or its modern equivalent, keep the word order where it is still correct Swedish, add no
interpretation, drop nothing (also page references and surrounding prose stay). Empty string if
nothing needs to change.
words: the words you replaced. old = as written in the saying, new = the modern word, kind =
"spelling" (same word, older spelling or grammatical form), "archaic" (a different, older word) or
"dialect".
explain: true if a reader today might not understand the saying: an unknown plant, animal, day, tool,
word or custom, or a meaning that is not plain (for example what a figure of speech predicts). When in
doubt, true.
explain_what: what needs explaining, short; empty if explain is false.
unsure_meaning, unsure_modern, unsure_words: true wherever you are not certain."""

# The second round (2026-12-27): the fixes after the first one.
PROMPT2 = PROMPT.replace('"dialect".', '''"dialect", or "form" for a mere sound, spelling or grammatical form of the
same word ("e" for "är", "stjärnur" for "stjärnorna", "sitta" for "sitter"). Use "archaic" or "dialect"
only where the modern word is a different word.''') + """

The translation must read as Swedish written today. Replace every old or dialect word, also inside the
line: "blädror" or "bublor" is "bubblor", "långsamt regn" is "långvarigt regn", "ä" meaning "I" is "jag".
Replace old grammar and word order ("Den tolfte dag", "skola många dö", "Tå skal"). Before you answer,
read your translation again: a reader who knows no old Swedish must understand every word in it.
Do not set explain only because of a word that your word list and translation already make clear."""

ITEM = {
    "type": "object",
    "properties": {
        "i": {"type": "integer"},
        "meaning": {"type": "string"},
        "modern": {"type": "string"},
        "words": {"type": "array", "items": {"type": "object", "properties": {
            "old": {"type": "string"}, "new": {"type": "string"},
            "kind": {"type": "string", "enum": ["spelling", "archaic", "dialect"]}},
            "required": ["old", "new", "kind"]}},
        "explain": {"type": "boolean"},
        "explain_what": {"type": "string"},
        "unsure_meaning": {"type": "boolean"},
        "unsure_modern": {"type": "boolean"},
        "unsure_words": {"type": "boolean"},
    },
}
ITEM["required"] = ITEM["propertyOrdering"] = list(ITEM["properties"])


def local(node):
    return str(node).rsplit("/", 1)[-1]


def sayings():
    """{id: record} of every saying with a Swedish wording or translation."""
    loaded = load(ROOT / "graph")
    g, v = loaded.data, vocab(loaded.base)
    label = lambda n: next((str(x) for p in (SKOS.prefLabel, RDFS.label, v.hasTitle)
                            for x in g.objects(n, p) if getattr(x, "language", "sv") in ("sv", None)), local(n))
    attestations = {}
    for att, saying in g.subject_objects(v.attests):
        attestations.setdefault(saying, []).append(att)
    out = {}
    for path in (ROOT / "graph" / "sayings").rglob("*.ttl"):
        s = URIRef(f"{loaded.base}saying/{path.stem}")
        native = path.parent.name == "sv"
        texts = [str(t) for t in g.objects(s, v.hasText if native else v.swedishText) if t.language == "sv"]
        if not texts:
            continue
        atts = attestations.get(s, [])
        known = {
            "day": " / ".join(sorted(str(x) for x in g.objects(s, v.dayName))),
            "date": " ".join(str(x)[2:] for x in g.objects(s, v.calendarDay)),
            "year": " ".join(sorted({str(y) for a in atts for y in g.objects(a, v.attestedDate)})),
            "source": "; ".join(sorted({label(x) for x in g.objects(s, v.hasPrimarySource)})),
            "topic": ", ".join(sorted(str(x) for x in g.objects(s, v.hasTopic))),
            "motif": "; ".join(sorted(label(m) for m in g.objects(s, v.hasMotif))),
        }
        out[path.stem] = {
            "id": path.stem, "native": native, "lang": path.parent.name, "text": " / ".join(sorted(texts)),
            "test": " ".join(local(x) for x in g.objects(s, v.hasTestabilityClass)),
            "kinds": [local(k) for m in g.objects(s, v.hasMotif) for k in g.objects(m, v.hasMotifKind)],
        } | {k: x for k, x in known.items() if x}
    return out


def select():
    all_ = sayings()
    native = sorted((s for s in all_.values() if s["native"]), key=lambda s: s["id"])
    rng = random.Random(310)
    picked = {}

    def take(group, pool, n=None):
        pool = [s for s in pool if s["id"] not in picked]
        for s in pool if n is None else rng.sample(pool, min(n, len(pool))):
            picked[s["id"]] = s | {"group": group}

    def has(pattern, pool=native):
        return [s for s in pool if re.search(pattern, s["text"], re.I)]

    take("named", has(r"blädr|bläddr|bublor"))
    foreign = sorted((s for s in all_.values() if not s["native"]), key=lambda s: s["id"])
    take("named-translated", has(r"våtarv", foreign), 3)
    take("named-translated", has(r"herreman\b", foreign), 1)
    take("old", has(r"\b\w*(?:dt|hv|fv)\w*\b|\b(?:äro|bliver|skola|warder|och om)\b|w[aeiouåäö]"), 7)
    take("dialect", has(r"[ôâê]|\b(?:dä|int|te|sôm|ska'|bli'r|ä)\b"), 7)
    take("cryptic", [s for s in native if s["test"] == "not-testable" or {"image", "advice"} & set(s["kinds"])], 7)
    take("random", native, 50 - len(picked))

    OUT.mkdir(parents=True, exist_ok=True)
    write(OUT / "pilot-input.jsonl",
          [{k: v for k, v in s.items() if k not in ("kinds", "test", "native")} for s in picked.values()])
    print(f"{len(picked)} sayings; {len(native)} Swedish sayings in all; "
          f"{sum(len(s['text']) for s in native)} characters of Swedish text")


def write(path, rows):
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8", newline="\n")


def read(path):
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()]


def api_key():
    if sys.platform == "win32":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
                return winreg.QueryValueEx(h, "GEMINI_API_KEY")[0]
        except OSError:
            pass
    return os.environ.get("GEMINI_API_KEY") or sys.exit("GEMINI_API_KEY is not set")


def reply(body):
    """The raw reply to ``body``, from the cache or from Gemini."""
    data = json.dumps(body, ensure_ascii=False, sort_keys=True).encode("utf-8")
    cached = OUT / "replies" / f"{hashlib.sha256(MODEL.encode() + data).hexdigest()[:16]}.json"
    if cached.exists():
        return json.loads(cached.read_text(encoding="utf-8"))
    for wait in (5, 20, 60, None):
        try:
            request = urllib.request.Request(
                API, data, {"Content-Type": "application/json", "x-goog-api-key": api_key()})
            with urllib.request.urlopen(request, timeout=600) as r:
                answer = json.load(r)
            break
        except (urllib.error.URLError, TimeoutError) as e:
            if wait is None:
                sys.exit(f"Gemini failed: {e}")
            time.sleep(wait)
    cached.parent.mkdir(parents=True, exist_ok=True)
    cached.write_text(json.dumps(answer, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return answer


def gemini(second=False):
    items = read(OUT / "pilot-input.jsonl")
    prompt, item, level, name = PROMPT, ITEM, "low", "pilot-gemini.jsonl"
    if second:
        january = {r["id"] for r in read(OUT / "january-input.jsonl")}
        items = [s for s in items if s["id"] not in january]
        item = json.loads(json.dumps(ITEM))
        item["properties"]["words"]["items"]["properties"]["kind"]["enum"].append("form")
        prompt, level, name = PROMPT2, "medium", "pilot2-gemini.jsonl"
    rows, spent = [], {"prompt": 0, "answer": 0, "thinking": 0}
    for start in range(0, len(items), BATCH):
        batch = items[start:start + BATCH]
        lines = "\n".join(json.dumps(
            {"i": n} | {k: v for k, v in s.items() if k not in ("id", "lang", "group")}, ensure_ascii=False)
            for n, s in enumerate(batch))
        data = reply({
            "systemInstruction": {"parts": [{"text": prompt}]},
            "contents": [{"role": "user", "parts": [{"text": lines}]}],
            "generationConfig": {"responseMimeType": "application/json",
                                 "responseJsonSchema": {"type": "array", "items": item},
                                 "thinkingConfig": {"thinkingLevel": level}},
        })
        parts = data["candidates"][0]["content"]["parts"]
        answer = {a["i"]: a for a in json.loads("".join(p.get("text", "") for p in parts if not p.get("thought")))}
        rows += [{"id": s["id"]} | {k: v for k, v in answer[n].items() if k != "i"}
                 for n, s in enumerate(batch) if n in answer]
        usage = data.get("usageMetadata", {})
        for key, field in (("prompt", "promptTokenCount"), ("answer", "candidatesTokenCount"),
                           ("thinking", "thoughtsTokenCount")):
            spent[key] += usage.get(field, 0)
    write(OUT / name, rows)
    print(f"{len(rows)} of {len(items)} answered; tokens {spent}")


OLD = r"blädr|bläddr|bublor|långsam|\bej\b|\bicke\b|\bäro\b|\bskola\b|hv|dt\b|w|\btå\b|\bthen\b"


def check():
    """Second-round translations that still hold an old word or spelling."""
    texts = {s["id"]: s["text"] for s in read(OUT / "pilot-input.jsonl")}
    for n, r in enumerate(read(OUT / "pilot2-gemini.jsonl")):
        modern = r["modern"] or texts[r["id"]]
        left = re.findall(OLD, modern, re.I) + [w["old"] for w in r["words"] if w["kind"] in ("archaic", "dialect")
                                                  and re.search(rf"(?<!\w){re.escape(w['old'])}(?!\w)", modern, re.I)]
        if left:
            print(n, left, "|", modern)


if __name__ == "__main__":
    {"select": select, "gemini": gemini, "gemini2": lambda: gemini(True), "check": check}[sys.argv[1]]()
