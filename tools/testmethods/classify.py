# /// script
# requires-python = ">=3.11"
# dependencies = ["httpx"]
# ///
"""Sort each testable saying into closed codes with Gemini (story 4.2).

    uv run tools/testmethods/classify.py --pilot     200 sayings, 100 of each class
    uv run tools/testmethods/classify.py             every saying not coded yet
    uv run tools/testmethods/classify.py --recheck   a second, stricter look at every "none"
    uv run tools/testmethods/classify.py --not-testable   write the list the importer reclassifies from

Writes research/testing/method-codes.jsonl, one line per saying; a saying already there is not
sent again. The model only returns codes from the lists below, never public text. The API key
is read from the Windows user variable GEMINI_API_KEY and is never printed or saved.
"""
import argparse
import json
import os
import random
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[2]
RESEARCH = ROOT / "_bmad-output" / "initiative-vaderlore-och-historia" / "research"
CODES = RESEARCH / "testing" / "method-codes.jsonl"
MODEL = "gemini-3.8-flash"
API = "https://generativelanguage.googleapis.com/v1beta/models"
BATCH = 100

SIGNS = ["date_only", "any_weather", "rain", "dry", "clear", "cloudy", "cold", "warm", "wind", "thunder", "snow", "frost",
         "fog", "animals_plants", "sky", "other"]
OUTCOMES = ["temperature", "frost", "rain", "snow", "wind", "thunder", "harvest", "nature", "weather", "none"]
PROTOCOLS = ["evening_sky", "morning_sky", "sun_moon_look", "moon_phase", "stars_lights", "clouds", "fog_dew",
             "wind", "weather_now", "birds", "small_animals", "mammals_fish", "plants", "home_body_sound",
             "other", "none"]
HORIZONS = ["days", "season"]
SEASONS = ["any", "spring", "summer", "autumn", "winter"]
WHY = {"advice": "advice about work or conduct, no forecast", "custom": "describes a custom, no forecast",
       "description": "describes, no forecast", "metaphor": "a figure of speech, no forecast",
       "unclear": "too unclear or fragmentary to test", "no_prediction": "predicts nothing about weather, crops or nature"}
REASONS = list(WHY)

COMMON = """You sort old weather sayings. Each item has the saying (often in Swedish) and sometimes a short
English note about it. Answer with codes only, one object per item, in the same order.

Code "none" ONLY when nothing can be checked: the saying predicts nothing observable (pure advice about
work, a custom, a description, a figure of speech about people, or a fragment too unclear to read). Then
give the reason code. A false, odd or superstitious prediction is still testable: do not code it "none".
"""
RULES = {
    "historical-data": COMMON + """
These sayings are tied to a date, feast, month or season.
sign: what must be observed at that time for the prediction to apply. date_only = no condition, the time
itself is the claim ("April is cold"). any_weather = whatever the weather is then, it is said to last or return
("the weather on this day holds for forty days"). In "if it rains on X the hay is poor" the sign is rain.
outcome: what is predicted. temperature (cold, heat, mildness, length of winter), frost, rain (also dry
weather and drought), snow, wind, thunder, harvest (crops, hay, fruit, grain, catch), nature (when animals
or plants appear or behave), weather (weather in general, good or bad), none.
""",
    "observation": COMMON + """
These sayings predict from something one can watch.
type: what is watched. evening_sky (colour or look of the sky or sunset in the evening), morning_sky,
sun_moon_look (halo, rings, colour, sun dogs), moon_phase (new or full moon, position), stars_lights
(stars, aurora, rainbow, lightning seen), clouds, fog_dew (fog, mist, dew, rime), wind, weather_now
(today's rain, snow, cold, thunder predicts later weather), birds, small_animals (insects, spiders,
frogs, snakes), mammals_fish (cattle, pets, wild animals, fish, people), plants, home_body_sound (smoke,
fire, salt, sounds carrying, aches), other, none.
horizon: days = what follows within days; season = a coming season, harvest or year.
season: when the sign can be watched in Sweden; any if all year.
""",
}


RECHECK = """
These items were first coded "none". Look again. Give a real code if the saying states or implies, even
indirectly or in a figure of speech, anything about weather, crops, plants or animals that could be checked
("February rain only fills ditches" = rain in February is bad for the harvest; "St Swithun christens the
apples" = it rains on St Swithun). Keep "none" for advice about work or clothes, custom, wishes, prayers,
pure description of what is already happening, and predictions only about people (war, death, luck).
"""


def is_none(code):
    return code.get("outcome") == "none" or code.get("type") == "none"


def schema(cls):
    codes = ({"sign": SIGNS, "outcome": OUTCOMES} if cls == "historical-data"
             else {"type": PROTOCOLS, "horizon": HORIZONS, "season": SEASONS})
    props = {"i": {"type": "integer"}} | {k: {"type": "string", "enum": v} for k, v in codes.items()}
    item = {"type": "object", "properties": props | {"reason": {"type": "string", "enum": REASONS}},
            "required": list(props)}
    return {"type": "array", "items": item}


def api_key():
    if sys.platform == "win32":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
                return winreg.QueryValueEx(h, "GEMINI_API_KEY")[0]
        except OSError:
            pass
    return os.environ.get("GEMINI_API_KEY") or sys.exit("GEMINI_API_KEY is not set")


def literal(predicate, block):
    m = re.search(rf':{predicate} "((?:[^"\\]|\\.)*)"', block)
    return re.sub(r"\\(.)", r"\1", m[1]) if m else None


def sayings():
    """[{id, uid, cls, text, gloss}] for the class-1 and class-2 sayings, in id order."""
    glosses = {}
    for line in (RESEARCH / "content-volume" / "sayings.jsonl").read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if row.get("gloss"):
            glosses.setdefault(row.get("unique_id"), row["gloss"])
    out = []
    for f in (ROOT / "graph" / "sayings").rglob("*.ttl"):
        whole = f.read_text(encoding="utf-8")
        block = whole.split("\n\nattestation:")[0]
        cls = re.search(r":hasTestabilityClass testability:([\w-]+)", block)
        if not cls or cls[1] not in RULES:
            continue
        uid = re.search(r"unique_id (\w+)", whole)
        uid = uid[1] if uid else None
        out.append({"id": literal("hasID", block) or f.stem, "uid": uid, "cls": cls[1],
                    "text": literal("swedishText", block) or literal("hasText", block), "gloss": glosses.get(uid)})
    return sorted(out, key=lambda s: s["id"])


def ask(cls, batch, extra=""):
    prompt = "\n".join(json.dumps({"i": n, "saying": s["text"][:400]} | ({"note": s["gloss"][:200]} if s["gloss"] else {}),
                                  ensure_ascii=False) for n, s in enumerate(batch))
    body = {"systemInstruction": {"parts": [{"text": RULES[cls] + extra}]},
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json", "responseJsonSchema": schema(cls),
                                 "thinkingConfig": {"thinkingLevel": "low"}}}
    problem = None
    for wait in (5, 20, 60, 0):
        try:
            r = httpx.post(f"{API}/{MODEL}:generateContent", json=body, headers={"x-goog-api-key": api_key()}, timeout=600)
            if r.status_code == 200:
                data = r.json()
                parts = data["candidates"][0]["content"]["parts"]
                answer = json.loads("".join(p.get("text", "") for p in parts if not p.get("thought")))
                usage = data.get("usageMetadata", {})
                spent = (usage.get("promptTokenCount", 0),
                         usage.get("candidatesTokenCount", 0) + usage.get("thoughtsTokenCount", 0))
                found = {a["i"]: a for a in answer if 0 <= a.get("i", -1) < len(batch)}
                lines = [{"id": batch[n]["id"], "uid": batch[n]["uid"], "cls": cls} | {k: v for k, v in a.items() if k != "i"}
                         for n, a in sorted(found.items())]
                return lines, spent
            problem = f"HTTP {r.status_code}"
        except (httpx.TransportError, KeyError, IndexError, ValueError) as e:
            problem = type(e).__name__
        time.sleep(wait)
    print("batch failed:", problem)
    return [], (0, 0)


def recheck():
    text = {s["id"]: s for s in sayings()}
    codes = [json.loads(x) for x in CODES.read_text(encoding="utf-8").splitlines()]
    todo = [c for c in codes if is_none(c) and not c.get("rechecked") and c["id"] in text]
    batches = [(cls, [text[c["id"]] for c in todo if c["cls"] == cls]) for cls in RULES]
    batches = [(cls, m[i:i + BATCH]) for cls, m in batches for i in range(0, len(m), BATCH)]
    with ThreadPoolExecutor(8) as pool:
        results = list(pool.map(lambda b: ask(*b, RECHECK), batches))
    second = {x["id"]: x for lines, _ in results for x in lines}
    back = 0
    for n, c in enumerate(codes):
        new = second.get(c["id"])
        if new:
            back += not is_none(new)
            codes[n] = (c if is_none(new) else new) | {"rechecked": True}
    CODES.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in codes), encoding="utf-8", newline="\n")
    print(f"rechecked {len(second)} of {len(todo)}, back to testable {back}; tokens in "
          f"{sum(s[0] for _, s in results)}, out {sum(s[1] for _, s in results)}")


def not_testable():
    """digests/not-testable-2.jsonl: the sayings still coded "none", with the reason."""
    digests = RESEARCH / "content-volume" / "digests"
    old = {json.loads(x)["unique_id"] for x in (digests / "not-testable-1.jsonl").read_text(encoding="utf-8").splitlines()}
    out = {}
    for code in map(json.loads, CODES.read_text(encoding="utf-8").splitlines()):
        if code["uid"] and code["uid"] not in old and is_none(code):
            reason = WHY.get(code.get("reason"), WHY["no_prediction"])
            out[code["uid"]] = f"{reason} (story 4.2, sorted by {MODEL} twice, checked by sample)"
    (digests / "not-testable-2.jsonl").write_text(
        "".join(json.dumps({"unique_id": u, "reason": r}, ensure_ascii=False) + "\n" for u, r in sorted(out.items())),
        encoding="utf-8", newline="\n")
    print(f"{len(out)} not testable")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--recheck", action="store_true")
    parser.add_argument("--not-testable", action="store_true")
    args = parser.parse_args()
    if args.not_testable:
        return not_testable()
    if args.recheck:
        return recheck()
    CODES.parent.mkdir(parents=True, exist_ok=True)
    done = {(c["id"], c["cls"]) for c in map(json.loads, CODES.read_text(encoding="utf-8").splitlines())} if CODES.exists() else set()  # a saying that changes class is coded again
    todo = sayings()
    if args.pilot:
        rng = random.Random(42)
        todo = [s for cls in RULES for s in rng.sample([x for x in todo if x["cls"] == cls], 100)]
    todo = [s for s in todo if (s["id"], s["cls"]) not in done]
    batches = []
    for cls in RULES:
        mine = [s for s in todo if s["cls"] == cls]
        batches += [(cls, mine[i:i + BATCH]) for i in range(0, len(mine), BATCH)]
    print(f"{len(todo)} sayings in {len(batches)} batches")
    coded, tokens_in, tokens_out = 0, 0, 0
    with ThreadPoolExecutor(8) as pool, CODES.open("a", encoding="utf-8", newline="\n") as out:
        for future in as_completed([pool.submit(ask, *b) for b in batches]):
            lines, spent = future.result()
            out.writelines(json.dumps(x, ensure_ascii=False) + "\n" for x in lines)
            out.flush()
            coded, tokens_in, tokens_out = coded + len(lines), tokens_in + spent[0], tokens_out + spent[1]
    print(f"coded {coded}, missing {len(todo) - coded}; tokens in {tokens_in}, out {tokens_out}")


if __name__ == "__main__":
    main()
