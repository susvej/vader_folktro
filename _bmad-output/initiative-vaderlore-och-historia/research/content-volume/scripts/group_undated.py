# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy", "httpx"]
# ///
"""Group the sayings that are in no dated motif into motifs (story 3.5).

Stage 1 is local and free (Ollama, bge-m3); it only proposes candidates. Stage 2 is the
Gemini API, which makes every grouping decision. Started from tools/grouping/local_group_trial.py.

  uv run group_undated.py candidates                     embed, build the pool, cut the batches
  uv run group_undated.py gemini  --run pilot --batches 0,7,31
  uv run group_undated.py merge   --run pilot            join motifs split across batches
  uv run group_undated.py loners  --run pilot            second look at every lone saying
  uv run group_undated.py triage                         keep, remove or unsure, for sayings flagged not observable
  uv run group_undated.py kinds   --run full             a kind for each dated motif with none
  uv run group_undated.py digest  --run full             write the digest the importer reads
  uv run group_undated.py show    --run pilot            motifs, averages, tokens, cost

Story 3.8, families (parent motifs) among lone sayings and small motifs:
  uv run group_undated.py family-candidates              cut the units into batches
  uv run group_undated.py families --run pilot --batches 3,9,20
  uv run group_undated.py family-merge --run pilot       join families split across batches
  uv run group_undated.py family-proposal --run pilot    the families and the cost, for the owner
  uv run group_undated.py family-digest --run full       write the approved families

Work files and raw responses: imports/grouping/. Every response is saved under a hash of its
request, so a stopped run resumes without paying twice. The key is read from the Windows user
variable GEMINI_API_KEY, goes only into the request header, and is never printed or saved.
"""
import argparse, hashlib, heapq, json, os, re, sys, time, unicodedata
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx
import numpy as np

CV = Path(__file__).resolve().parents[1]
ROOT = CV.parents[3]
DIGESTS = CV / "digests"
OUT = CV / "imports" / "grouping"
RESPONSES = OUT / "responses"
MODEL = "gemini-3.8-flash"
THINKING = "medium"
API = "https://generativelanguage.googleapis.com/v1beta/models"
# USD per million tokens, output including thinking (aistudio.google.com/docs/pricing, read 2026-12-26)
PRICES = {"until 2026-12-31": (0.75, 3.75), "from 2027-01-01": (1.50, 7.50)}
BATCH, NEIGHBOURS, DATED_PER_SAYING, DATED_PER_BATCH = 120, 15, 5, 40

# --- the graph and the digests -------------------------------------------------------------


def rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def literal(pred, text):
    m = re.search(rf':{pred} "((?:[^"\\]|\\.)*)"@(\w+)', text)
    return (re.sub(r"\\(.)", r"\1", m[1]), m[2]) if m else (None, None)


def glosses():
    """{unique_id: the extractor's short English note on what the saying is about}: it holds
    context the wording lost ("Winter Thunder: ...")."""
    out = {}
    for r in rows(CV / "sayings.jsonl"):
        if r.get("gloss"):
            out.setdefault(r.get("unique_id"), r["gloss"])
    return out


def read_sayings():
    """{key: {lang, text, sv}}; the key is the unique_id, or :hasID for a hand-written saying."""
    out = {}
    for f in sorted((ROOT / "graph" / "sayings").rglob("*.ttl")):
        t = f.read_text(encoding="utf-8")
        m = re.search(r"^saying:(\S+)\s*\n\s+a :Saying", t, re.M)
        if not m:
            continue
        uid = re.search(r"^#.*unique_id ([^\s,)]+)", t, re.M)
        text, lang = literal("hasText", t)
        sv = text if lang == "sv" else literal("swedishText", t)[0]
        out[uid[1] if uid else m[1]] = {"lang": lang, "text": text, "sv": sv or text, "id": m[1]}
    return out


def read_dated():
    """The dated motifs, from the digests (the motif file will later hold this story's too)."""
    return {e["motif"]: {"label": e["label"], "kind": e.get("kind"), "keys": e["unique_ids"]}
            for p in sorted(DIGESTS.glob("variants-*.jsonl")) for e in rows(p)}


def embed(texts):
    out = []
    with httpx.Client(timeout=600) as c:
        for i in range(0, len(texts), 64):
            r = c.post("http://localhost:11434/api/embed", json={"model": "bge-m3", "input": texts[i:i + 64]})
            r.raise_for_status()
            out.extend(r.json()["embeddings"])
    e = np.asarray(out, dtype=np.float32)
    return e / np.linalg.norm(e, axis=1, keepdims=True)


def embeddings(sayings):
    """The sayings' vectors; only texts not embedded before are sent to Ollama."""
    cache, keys = OUT / "emb.npz", sorted(sayings)
    stamp = [hashlib.sha1(sayings[k]["sv"].encode()).hexdigest() for k in keys]
    known = {}
    if cache.exists():
        z = np.load(cache)
        if "stamps" in z:
            known = dict(zip(z["stamps"].tolist(), z["E"]))
    new = {s: sayings[k]["sv"] for k, s in zip(keys, stamp) if s not in known}
    if new:
        t0 = time.time()
        known.update(zip(new, embed(list(new.values()))))
        np.savez(cache, E=np.stack(list(known.values())).astype(np.float16), stamps=np.array(list(known)))
        print(f"embedded {len(new)} texts in {time.time() - t0:.0f}s")
    return keys, np.stack([known[s] for s in stamp]).astype(np.float32)


class Data:
    def __init__(self):
        self.sayings, self.dated, self.gloss = read_sayings(), read_dated(), glosses()
        self.keys, self.E = embeddings(self.sayings)
        self.row = {k: i for i, k in enumerate(self.keys)}
        in_dated = {k for m in self.dated.values() for k in m["keys"]}
        self.pool = [k for k in self.keys if k not in in_dated]
        self.dated_members = [(k, m) for m in sorted(self.dated) for k in self.dated[m]["keys"] if k in self.row]
        self.D = self.E[[self.row[k] for k, _ in self.dated_members]]

    def vec(self, key):
        return self.E[self.row[key]]

    def near_dated(self, v, n):
        """The n nearest dated motifs, each by its nearest member: [(similarity, motif id)]."""
        sim, best = self.D @ v, {}
        for i in np.argsort(-sim, kind="stable")[:n * 12]:
            best.setdefault(self.dated_members[i][1], float(sim[i]))
            if len(best) == n:
                break
        return [(s, m) for m, s in best.items()]

    def line(self, key):
        s = self.sayings[key]
        note = f" (not: {self.gloss[key]})" if key in self.gloss else ""
        return (f"[sv] {s['text']}" if s["lang"] == "sv" else f"[{s['lang']}] {s['text']} || {s['sv']}") + note


# --- stage 1: candidates -------------------------------------------------------------------


def cut_batches(X, order):
    """Join the two nearest groups of sayings (average linkage), again and again, as long as
    the result fits a batch; then pack the small groups left. Deterministic. Of the ways tried
    (growing from a seed, halving), this one keeps most near neighbours in the same batch."""
    n = len(X)
    C, size, version = X.astype(np.float64), np.ones(n, int), np.zeros(n, int)
    members = {i: [i] for i in range(n)}
    linked = [set() for _ in range(n)]
    for i in range(n):
        for j in order[i].tolist():
            linked[i].add(j)
            linked[j].add(i)
    heap = [(-float(C[i] @ C[j]), i, j, 0, 0) for i in range(n) for j in linked[i] if i < j]
    heapq.heapify(heap)
    while heap:
        _, i, j, vi, vj = heapq.heappop(heap)
        if i not in members or j not in members or (version[i], version[j]) != (vi, vj) or size[i] + size[j] > BATCH:
            continue
        members[i] += members.pop(j)
        C[i] += C[j]
        size[i] += size[j]
        version[i] += 1
        for k in linked[j] - {i}:
            linked[k].discard(j)
            linked[k].add(i)
        linked[i] = (linked[i] | linked[j]) - {i, j}
        for k in sorted(linked[i]):
            if size[i] + size[k] <= BATCH:
                x, y = min(i, k), max(i, k)
                heapq.heappush(heap, (-float(C[i] @ C[k]) / (size[i] * size[k]), x, y, int(version[x]), int(version[y])))
    out = []
    for group in sorted(members.values(), key=lambda m: (-len(m), min(m))):
        room = [(float(X[group].mean(0) @ X[b].mean(0)), -k) for k, b in enumerate(out) if len(b) + len(group) <= BATCH]
        if room and len(group) < BATCH // 2 and len(out) * BATCH >= n:
            out[-max(room)[1]] += group
        else:
            out.append(list(group))
    return [sorted(b) for b in out]


def candidates(_args):
    d = Data()
    P = d.E[[d.row[k] for k in d.pool]]
    sims = P @ P.T
    np.fill_diagonal(sims, -1)
    near = np.argsort(-sims, axis=1, kind="stable")[:, :NEIGHBOURS]
    at = {k: i for i, k in enumerate(d.pool)}
    batches = []
    for batch in cut_batches(P, near):
        score = Counter()
        for i in batch:
            for s, m in d.near_dated(P[i], DATED_PER_SAYING):
                score[m] = max(score[m], s)
        top = sorted(score, key=lambda m: (-score[m], m))[:DATED_PER_BATCH]
        c = P[batch].mean(0)
        batches.append({"batch": len(batches), "sayings": [d.pool[i] for i in batch], "dated": top,
                        "cohesion": round(float(np.mean(P[batch] @ (c / np.linalg.norm(c)))), 3),
                        "dated_closeness": round(float(np.mean(sorted(score.values())[-DATED_PER_BATCH:])), 3)})
    (OUT / "batches.json").write_text(json.dumps(batches, ensure_ascii=False, indent=1), encoding="utf-8")
    home = np.empty(len(P), int)
    for b, part in enumerate(batches):
        home[[at[k] for k in part["sayings"]]] = b
    print(f"nearest five neighbours in the same batch: {np.mean(home[near[:, :5]] == home[:, None]):.0%}")
    print(f"sayings {len(d.keys)}, dated motifs {len(d.dated)}, pool {len(d.pool)}, batches {len(batches)}")
    for b in batches:
        print(f"{b['batch']:3} n={len(b['sayings']):3} cohesion {b['cohesion']:.2f} dated {b['dated_closeness']:.2f} | "
              + " / ".join(d.sayings[k]["sv"][:45] for k in b["sayings"][:60:20]))


# --- stage 2: Gemini -----------------------------------------------------------------------

RULES = """Du grupperar gamla väderordspråk i motiv. Varje ordspråk står på sitt originalspråk och, efter ||, i svensk översättning. Noten säger på engelska vad det handlar om; lita på den när ordalydelsen tappat sitt sammanhang.

Ett motiv är något som minst två ordspråk delar, på vilket språk som helst. Det har exakt en typ:
- prediction: samma tecken förutsäger samma sak ("Röd kvällshimmel ger vackert väder").
- image: samma särpräglade bild eller formulering, även om förutsägelserna skiljer sig.
- advice: samma råd om vad man ska göra.

Regler:
1. Ett gemensamt ämnesord räcker ALDRIG. "Handlar om månen" är inget motiv.
2. Ett ordspråk kan höra till flera motiv; tvinga inte fram skillnader, men lägg det bara i motiv det verkligen har. Ett dubbelrim ("aftonrodnad ger vackert väder, morgonrodnad ger regn") hör till motivet för vardera halvan, och till ett eget motiv för hela rimmet om minst två ordspråk har hela rimmet.
3. Samma tecken med motsatt utfall är skilda motiv. Ange dem som motsägelse bara när båda är prediction och gäller samma sak. Är du osäker: ange inget.
4. Olika tecken är skilda motiv: ring kring solen och ring kring månen, tidigt och sent lövfall, olika helgon, dagar och månader.
5. Olika utfall är skilda motiv, men nära varianter av samma utfall (regn, väta, blött väder) är samma.
6. "Evening red and morning gray" är samma ordspråk som kvällsrodnadsregeln, ingen egen regel.
7. Kräv inget datum. Ta aldrig bort ett ordspråk. Döm inte om det är sant.
8. Säger ett ordspråk bara "röd sol", "röd himmel" eller "röda moln" utan tid på dygnet, lägg det i det motiv om röd himmel som har samma utfall.
9. Etiketten är svensk, kort och säger vad ordspråken delar: tecken och utfall, bilden eller rådet. Exempel: "Dimma som stiger ger regn". Inga ämnesrubriker."""


def obj(**props):
    return {"type": "object", "properties": props, "required": list(props)}


def arr(items):
    return {"type": "array", "items": items}


INT, STR, KIND = {"type": "integer"}, {"type": "string"}, {"type": "string", "enum": ["prediction", "image", "advice"]}
PAIRS = arr(obj(a=STR, b=STR))
GROUP_SCHEMA = obj(motifs=arr(obj(id=STR, label=STR, kind=KIND, sayings=arr(INT))),
                   joins=arr(obj(motif=STR, sayings=arr(INT))), alone=arr(INT), contradictions=PAIRS)
MERGE_SCHEMA = obj(merges=arr(obj(motifs=arr(STR), label=STR, kind=KIND)), contradictions=PAIRS)
TRIAGE_SCHEMA = obj(keep=arr(INT), remove=arr(obj(saying=INT, reason=STR)), unsure=arr(obj(saying=INT, reason=STR)))
KINDS_SCHEMA = obj(kinds=arr(obj(motif=STR, kind=KIND)))


def api_key():
    if sys.platform == "win32":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
                return winreg.QueryValueEx(h, "GEMINI_API_KEY")[0]
        except OSError:
            pass
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        sys.exit("GEMINI_API_KEY is not set")
    return key


def bare_ids(x, key=""):
    """Gemini sometimes answers a motif's id with its label ("d1: Februari: ..."): keep the id."""
    if isinstance(x, dict):
        return {k: bare_ids(v, k) for k, v in x.items()}
    if isinstance(x, list):
        return [bare_ids(v, key) for v in x]
    if isinstance(x, str) and key in ("id", "motif", "motifs", "a", "b", "members", "families"):
        return re.sub(r"^([a-z]\d+):.*", r"\1", x, flags=re.S)
    return x


def ask(step, prompt, schema, attempt=0, rules=None, thinking=None):
    """One Gemini call, or its saved response. Returns the parsed answer (None if unusable)."""
    thinking = thinking or THINKING
    body = {"systemInstruction": {"parts": [{"text": rules or RULES}]},
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json", "responseJsonSchema": schema,
                                 "thinkingConfig": {"thinkingLevel": thinking}}}
    digest = hashlib.sha1(json.dumps([MODEL, body, attempt], sort_keys=True).encode()).hexdigest()[:16]
    path = RESPONSES / f"{step}-{digest}.json"
    if path.exists():
        saved = json.loads(path.read_text(encoding="utf-8"))
    else:
        for wait in (5, 20, 60, 0):
            try:
                r = httpx.post(f"{API}/{MODEL}:generateContent", json=body, headers={"x-goog-api-key": api_key()}, timeout=600)
            except httpx.TransportError as e:
                problem = type(e).__name__
            else:
                if r.status_code == 200:
                    break
                problem = f"HTTP {r.status_code}: {r.text[:400]}"
                if r.status_code not in (429, 500, 502, 503, 504):
                    raise SystemExit(f"{step}: {problem}")
            if not wait:
                raise SystemExit(f"{step}: gave up after {problem}")
            print(f"  {step}: {problem[:100]}; waiting {wait}s", flush=True)
            time.sleep(wait)
        saved = {"step": step, "model": MODEL, "thinking": thinking, "attempt": attempt, "prompt": prompt, "response": r.json()}
        path.write_text(json.dumps(saved, ensure_ascii=False, indent=1), encoding="utf-8")
    USED.append(path.name)
    try:
        parts = saved["response"]["candidates"][0]["content"]["parts"]
        return bare_ids(json.loads("".join(p.get("text", "") for p in parts if not p.get("thought"))))
    except (KeyError, IndexError, ValueError):
        return None


USED: list[str] = []  # the saved responses this command used, for the token count


def ask_checked(step, prompt, schema, check, tries=2, tolerate=0, **how):
    """Ask, check, and ask again when the check finds more than ``tolerate`` problems. Keeps
    the best answer."""
    best = None
    for attempt in range(tries):
        answer = ask(step, prompt, schema, attempt, **how)
        problems = ["no usable answer"] if answer is None else check(answer)
        if answer is not None and (best is None or len(problems) < len(best[1])):
            best = (answer, problems)
        if len(problems) <= tolerate:
            break
        print(f"  {step} attempt {attempt + 1}: {len(problems)} problem(s): {'; '.join(problems[:4])}", flush=True)
    if best is None:
        raise SystemExit(f"{step}: no usable answer after {tries} attempts")
    return best[0]


def parallel(function, items):
    with ThreadPoolExecutor(8) as ex:
        return list(ex.map(function, items))


def group_problems(answer, n, refs):
    ids = [m["id"] for m in answer["motifs"]]
    placed = [i for m in answer["motifs"] + answer["joins"] for i in m["sayings"]]
    out = [f"unknown saying {i}" for i in {*placed, *answer["alone"]} if not 0 < i <= n]
    out += [f"saying {i} missing" for i in range(1, n + 1) if i not in {*placed, *answer["alone"]}]
    out += [f"saying {i} alone and in a motif" for i in set(placed) & set(answer["alone"])]
    out += [f"unknown motif {j['motif']}" for j in answer["joins"] if j["motif"] not in refs]
    out += [f"motif {m['id']} has fewer than two sayings" for m in answer["motifs"] if len(set(m["sayings"])) < 2]
    out += [f"motif id {i} used twice" for i, c in Counter(ids).items() if c > 1 or i in refs]
    out += [f"motif {m['id']} has no label" for m in answer["motifs"] if not m["label"].strip()]
    return out


# A run's state: {"motifs": {id: {label, kind, keys}}, "joins": {dated id: [keys]}, "alone": [keys],
# "contradictions": [[id, id]], "responses": [files]}. New motif ids are temporary ("b0-m3").

def load(run, d):
    """The run's state, without sayings removed from the graph since."""
    state = json.loads((OUT / f"state-{run}.json").read_text(encoding="utf-8"))
    left = lambda keys: [k for k in keys if k in d.sayings]  # noqa: E731
    state["sayings"], state["alone"] = left(state["sayings"]), left(state["alone"])
    state["joins"] = {m: left(v) for m, v in state["joins"].items() if left(v)}
    state["motifs"] = {i: {**m, "keys": left(m["keys"])} for i, m in state["motifs"].items() if len(left(m["keys"])) > 1}
    return state


def save(run, state):
    placed = {k for m in state["motifs"].values() for k in m["keys"]} | {k for v in state["joins"].values() for k in v}
    state["alone"] = sorted(set(state["sayings"]) - placed)
    kinds = {i: m["kind"] for i, m in state["motifs"].items()}
    known = lambda i: i in kinds or i in DATED_IDS  # noqa: E731
    state["contradictions"] = sorted({tuple(sorted(p)) for p in state["contradictions"]
                                      if p[0] != p[1] and all(map(known, p)) and any(i in kinds for i in p)
                                      and all(kinds.get(i, "prediction") == "prediction" for i in p)})
    state["responses"] = sorted({*state.get("responses", []), *USED})
    (OUT / f"state-{run}.json").write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"state-{run}: {len(state['motifs'])} new motifs, {len(state['joins'])} dated motifs joined, "
          f"{len(state['alone'])} of {len(state['sayings'])} alone, {len(state['contradictions'])} contradictions")


DATED_IDS: set[str] = set()


def add_answer(state, answer, keys, refs, prefix):
    """Take a grouping answer into the state. Unknown numbers are dropped; what is then
    placed nowhere stays alone (``save``) and gets the second look."""
    pick = lambda nums: sorted({keys[i - 1] for i in nums if 0 < i <= len(keys)})  # noqa: E731
    names = dict(refs)
    for n, m in enumerate(answer["motifs"], 1):
        members = pick(m["sayings"])
        if len(members) > 1 and m["label"].strip() and m["id"] not in refs:
            names[m["id"]] = f"{prefix}-m{n}"
            state["motifs"][f"{prefix}-m{n}"] = {"label": m["label"].strip(), "kind": m["kind"], "keys": members}
    for j in answer["joins"]:
        target = refs.get(j["motif"])
        if target in state["motifs"]:
            state["motifs"][target]["keys"] = sorted({*state["motifs"][target]["keys"], *pick(j["sayings"])})
        elif target and pick(j["sayings"]):
            state["joins"][target] = sorted({*state["joins"].get(target, []), *pick(j["sayings"])})
    state["contradictions"] += [[names[c["a"]], names[c["b"]]] for c in answer["contradictions"]
                                if c["a"] in names and c["b"] in names]


def motif_text(d, m, examples=2):
    kind = f" ({m['kind']})" if m["kind"] else ""
    shown = [k for k in m["keys"] if k in d.sayings][:examples]
    return f"{m['label']}{kind}\n" + "".join(f"   t.ex. {d.sayings[k]['sv']}\n" for k in shown)


GROUP_TASK = """
Uppgift: gå igenom ordspråken nedan ett och ett.
- motifs: nya motiv som minst två av ordspråken delar (id "n1", "n2" …, etikett, typ, ordspråkens nummer).
- joins: ordspråk som säger samma sak som ett av de befintliga motiven (motivets id). Skapa inget nytt motiv som upprepar ett befintligt. Befintliga motiv med dag eller månad gäller den dagen: lägg bara dit ordspråk som säger samma regel.
- alone: ordspråk som inte delar förutsägelse, bild eller råd med något annat här.
- contradictions: par av motiv-id som motsäger varandra (regel 3).
Varje nummer ska finnas i minst ett motiv, i joins eller i alone, och aldrig både i alone och i ett motiv."""


def gemini(args):
    d = Data()
    batches = json.loads((OUT / "batches.json").read_text(encoding="utf-8"))
    chosen = [batches[int(i)] for i in args.batches.split(",")] if args.batches else batches
    state = {"batches": [b["batch"] for b in chosen], "sayings": [k for b in chosen for k in b["sayings"]],
             "motifs": {}, "joins": {}, "contradictions": []}

    def one(b):
        refs = {f"d{i}": m for i, m in enumerate(b["dated"], 1)}
        prompt = (GROUP_TASK + "\n\nBefintliga motiv:\n" + "".join(f"{r}: {motif_text(d, d.dated[m])}" for r, m in refs.items())
                  + "\nOrdspråk:\n" + "\n".join(f"{i}. {d.line(k)}" for i, k in enumerate(b["sayings"], 1)))
        n = len(b["sayings"])
        return b, refs, ask_checked(f"group-{b['batch']:03}", prompt, GROUP_SCHEMA, lambda a: group_problems(a, n, refs), tolerate=5)  # a saying left out gets the second look

    for b, refs, answer in parallel(one, chosen):
        add_answer(state, answer, b["sayings"], refs, f"b{b['batch']}")
    save(args.run, state)


def motif_vectors(d, motifs):
    """Per motif, the mean of its label's embedding and its members' centroid."""
    ids = sorted(motifs)
    V = embed([motifs[i]["label"] for i in ids])
    for n, i in enumerate(ids):
        c = np.mean([d.vec(k) for k in motifs[i]["keys"] if k in d.row], axis=0)
        V[n] += c / np.linalg.norm(c)
    return ids, V / np.linalg.norm(V, axis=1, keepdims=True)


MERGE_TASK = """
Uppgift: motiven nedan gjordes i skilda omgångar, så samma motiv kan finnas flera gånger.
- merges: grupper av motiv-id (minst två) som är SAMMA motiv enligt reglerna, med en gemensam etikett och typ. Slå inte ihop motsatta utfall, olika tecken eller olika dagar. Högst ett id som börjar på "d" per grupp. Ett motiv för hela dubbelrimmet är inte samma som ett motiv för en av halvorna.
- contradictions: par av motiv-id som motsäger varandra (regel 3), minst ett av dem ett "n"-id."""


def merge(args):
    d = Data()
    state = load(args.run, d)
    ids, V = motif_vectors(d, state["motifs"])
    S = V @ V.T
    np.fill_diagonal(S, -1)
    # Small sets: grow from each motif not yet compared, over the nearest links; a set also
    # shows the dated motifs nearest to it.
    near = {i: [ids[j] for j in np.argsort(-S[n], kind="stable")[:6] if S[n, j] > 0.70] for n, i in enumerate(ids)}
    left, sets = set(ids), []
    for i in ids:
        if i not in left:
            continue
        chosen, queue = [], [i]
        while queue and len(chosen) < 30:
            j = queue.pop(0)
            if j in left:
                left.discard(j)
                chosen.append(j)
                queue += near[j]
        extra = [x for j in chosen for x in near[j] if x not in chosen]  # context from other sets
        sets.append(chosen + list(dict.fromkeys(extra))[:10])

    packed = []
    for s in sorted(sets, key=len, reverse=True):
        if packed and len(packed[-1]) + len(s) <= 30:
            packed[-1] = list(dict.fromkeys(packed[-1] + s))
        else:
            packed.append(s)
    sets = packed

    def one(members):
        dated = Counter()
        for i in members:
            for s, m in d.near_dated(V[ids.index(i)], 2):
                dated[m] = max(dated[m], s)
        refs = {f"n{n}": i for n, i in enumerate(members, 1)}
        refs |= {f"d{n}": m for n, m in enumerate(sorted(dated, key=lambda m: (-dated[m], m))[:15], 1)}
        prompt = MERGE_TASK + "\n\nMotiv:\n" + "".join(f"{r}: {motif_text(d, state['motifs'].get(i) or d.dated[i], 3)}" for r, i in refs.items())

        def check(a):
            return ([f"unknown motif {x}" for g in a["merges"] for x in g["motifs"] if x not in refs]
                    + ["two dated motifs in one merge" for g in a["merges"] if sum(x[:1] == "d" for x in g["motifs"]) > 1])
        return refs, ask_checked("merge", prompt, MERGE_SCHEMA, check)

    parent = {}

    def root(i):
        while i in parent:
            i = parent[i]
        return i

    pairs, relabel, merged = [], {}, 0
    for refs, a in parallel(one, [s for s in sets if s]):
        for g in a["merges"]:
            group = sorted({root(refs[x]) for x in g["motifs"] if x in refs}, key=lambda i: (i not in d.dated, i))
            if len(group) < 2 or sum(i in d.dated for i in group) > 1:
                continue
            for i in group[1:]:
                parent[i] = group[0]
                merged += 1
            relabel[group[0]] = (g["label"].strip(), g["kind"])
        pairs += [[refs[c["a"]], refs[c["b"]]] for c in a["contradictions"] if c["a"] in refs and c["b"] in refs]
    motifs = {}
    for i, m in state["motifs"].items():
        r = root(i)
        if r in d.dated:
            state["joins"][r] = sorted({*state["joins"].get(r, []), *m["keys"]})
            continue
        t = motifs.setdefault(r, {**state["motifs"][r], "keys": []})
        t["keys"] = sorted({*t["keys"], *m["keys"]})
        if relabel.get(r, ("",))[0]:
            t["label"], t["kind"] = relabel[r]
    state["motifs"] = motifs
    state["contradictions"] = [[root(a), root(b)] for a, b in state["contradictions"] + pairs]
    print(f"{len(sets)} set(s) compared, {merged} motifs merged into another")
    save(args.run, state)


LONER_TASK = """
Uppgift: ordspråken nedan blev utan motiv i första omgången. Jämför vart och ett med motiven och med de andra ordspråken.
- joins: ordspråk som hör till ett av motiven (motivets id).
- motifs: nya motiv som minst två av ordspråken delar (id "x1", "x2" …), om inget av motiven passar.
- alone: ordspråk som fortfarande inte delar något. Det är ett bra svar; tvinga inte in dem.
- contradictions: par av motiv-id som motsäger varandra (regel 3).
Varje nummer ska finnas i minst ett motiv, i joins eller i alone, och aldrig både i alone och i ett motiv."""


def loners(args):
    d = Data()
    state = load(args.run, d)
    ids, V = motif_vectors(d, state["motifs"])
    left, sets = list(state["alone"]), []
    while left:  # sets of 40 lone sayings that lie near each other
        L = np.stack([d.vec(k) for k in left])
        pick = set(np.argsort(-(L @ L[0]), kind="stable")[:40].tolist())
        sets.append([k for n, k in enumerate(left) if n in pick])
        left = [k for n, k in enumerate(left) if n not in pick]

    def one(item):
        n, keys = item
        score = Counter()
        for k in keys:
            sims = V @ d.vec(k)
            for j in np.argsort(-sims, kind="stable")[:4]:
                score[ids[j]] = max(score[ids[j]], float(sims[j]))
            for s, m in d.near_dated(d.vec(k), 2):
                score[m] = max(score[m], s)
        refs = {f"m{i}": m for i, m in enumerate(sorted(score, key=lambda m: (-score[m], m)), 1)}
        prompt = (LONER_TASK + "\n\nMotiv:\n" + "".join(f"{r}: {motif_text(d, state['motifs'].get(m) or d.dated[m], 1)}" for r, m in refs.items())
                  + "\nOrdspråk:\n" + "\n".join(f"{i}. {d.line(k)}" for i, k in enumerate(keys, 1)))
        return n, keys, refs, ask_checked("loners", prompt, GROUP_SCHEMA, lambda a: group_problems(a, len(keys), refs), tolerate=3)

    again = len({i.split("-")[0] for i in state["motifs"] if i.startswith("l")})  # a later pass gets its own ids
    before = len(state["alone"])
    for n, keys, refs, answer in parallel(one, list(enumerate(sets))):
        add_answer(state, answer, keys, refs, f"l{again}-{n}")
    save(args.run, state)
    print(f"second look: {before} lone sayings, {len(state['alone'])} still alone")


def kinds(args):
    d = Data()
    todo = [m for m in sorted(d.dated) if not d.dated[m]["kind"]][:args.limit]
    chunks = [todo[i:i + 60] for i in range(0, len(todo), 60)]

    def one(chunk):
        refs = {f"d{i}": m for i, m in enumerate(chunk, 1)}
        prompt = ("\nUppgift: ange typen (prediction, image eller advice) för vart och ett av motiven nedan.\n\n"
                  + "".join(f"{r}: {motif_text(d, d.dated[m], 3)}" for r, m in refs.items()))
        a = ask_checked("kinds", prompt, KINDS_SCHEMA,
                        lambda a: [f"kinds for {len(a['kinds'])} of {len(refs)}"] if {k["motif"] for k in a["kinds"]} != set(refs) else [])
        return {refs[k["motif"]]: k["kind"] for k in a["kinds"] if k["motif"] in refs}

    found = {m: k for part in parallel(one, chunks) for m, k in part.items()}
    (OUT / f"kinds-{args.run}.json").write_text(json.dumps({"kinds": found, "responses": sorted(set(USED))}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"kinds: {len(found)} of {len(todo)}: {dict(Counter(found.values()))}")


# --- pre-check: which sayings are not about weather --------------------------------------------

TRIAGE_RULES = """Du sorterar gamla ordspråk åt en samling väderordspråk. Samlingen vill ha ordspråk vars mål är något konkret i den verkliga naturen: väder, årstider, himlen, skörden, djur och växter, och vad de förebådar, orsakar eller gör. Varje ordspråk står på originalspråket och, efter ||, på svenska. Noten säger på engelska vad det handlar om; lita på den när ordalydelsen tappat sitt sammanhang.

- keep: förutsägelser och tecken, vad ett visst väder gör med skörd, djur, natur eller hälsa, hur en viss vind, dag eller månad brukar vara, råd för sådd, skörd, sjöfart och kläder efter väder. Också bildspråk räknas, om det verkligen säger något om vädret ("Snön är den fattiges gödsel").
- remove: allmän livsvisdom som bara är klädd i väderord, väder som liknelse för människor, självklarheter ("Ingen sommar utan flugor"), skämt, citat och förbannelser utan väderkunskap, moderna påståenden, sägner utan väderregel.
- unsure: du kan inte avgöra det.

Döm inte om ordspråket är sant eller gammalt nog. Saknat datum är inget skäl. Väg över åt keep när det finns en verklig väderkunskap. Ge en kort svensk motivering för remove och unsure."""


def triage(args):
    """Sort the sayings flagged not observable into keep, remove and unsure. Half of the
    owner's removals are examples; the other half go in unmarked, to measure the catch."""
    d = Data()
    by_uid = defaultdict(list)
    for r in rows(CV / "sayings.jsonl"):
        by_uid[r.get("unique_id")].append(r)
    swedish = {e["unique_id"]: e["swedish"] for p in sorted(DIGESTS.glob("translations-*.jsonl")) for e in rows(p)}
    removed = sorted(e["unique_id"] for e in rows(DIGESTS / "removed-owner.jsonl") if e.get("by") == "owner")
    for k in removed:
        r = by_uid[k][0]
        d.sayings[k] = {"lang": r["lang"], "text": r["text"], "sv": swedish.get(k, r["text"])}
    shown, hidden = removed[::2], removed[1::2]
    todo = [k for k in d.pool if k in by_uid and not any(r.get("observable") for r in by_uid[k])]
    order = sorted(todo + hidden, key=lambda k: hashlib.sha1(k.encode()).hexdigest())
    chunks = [order[i:i + 100] for i in range(0, len(order), 100)]
    examples = "Exempel som ägaren har tagit bort:\n" + "\n".join(f"- {d.line(k)}" for k in shown)

    def one(keys):
        n = len(keys)
        prompt = (examples + "\n\nSortera varje nummer i exakt en av listorna keep, remove och unsure:\n"
                  + "\n".join(f"{i}. {d.line(k)}" for i, k in enumerate(keys, 1)))

        def check(a):
            got = Counter(a["keep"] + [x["saying"] for x in a["remove"] + a["unsure"]])
            return [f"saying {i} listed {got[i]} times" for i in range(1, n + 1) if got[i] != 1] + [f"unknown {i}" for i in got if not 0 < i <= n]
        a = ask_checked("triage", prompt, TRIAGE_SCHEMA, check, rules=TRIAGE_RULES, thinking="low")
        out = {k: ("keep", "") for k in keys}
        for name in ("unsure", "remove"):
            out.update({keys[x["saying"] - 1]: (name, x["reason"]) for x in a[name] if 0 < x["saying"] <= n})
        return out

    verdicts = {k: v for part in parallel(one, chunks) for k, v in part.items()}
    (OUT / "triage.json").write_text(json.dumps({"verdicts": {k: verdicts[k] for k in sorted(verdicts)}, "hidden": hidden,
                                                "responses": sorted(set(USED))}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("sorted", dict(Counter(verdicts[k][0] for k in todo)), "| hidden owner removals", dict(Counter(verdicts[k][0] for k in hidden)))
    used = tokens(set(USED))
    print("tokens", used, "cost now $%.2f" % (sum(i * 0.75 + o * 3.75 for _, i, o, _ in used.values()) / 1e6))


# --- story 3.8: families (parent motifs) -----------------------------------------------------
#
# Units are lone sayings ("s:<key>") and motifs of two or three sayings ("m:<motif id>"), read
# from the graph as story 3.5 left it. Larger motifs near a batch are shown as context and may
# join a family. bge-m3 only cuts the batches; Gemini decides every family; the owner approves.

SMALL_MOTIF, CONTEXT_PER_BATCH = 3, 15


def read_graph_motifs(d):
    """{motif id: {label, kind, keys}} from graph/variants/motifs.ttl (parents left out)."""
    text = (ROOT / "graph" / "variants" / "motifs.ttl").read_text(encoding="utf-8")
    key_of = {s["id"]: k for k, s in d.sayings.items()}
    out = {}
    for block in text.split("\n\n"):
        m = re.match(r"motif:(\S+)\s*\n\s+a :Motif", block.strip())
        if m and not m[1].startswith("fam-"):
            label = re.search(r'rdfs:label "((?:[^"\\]|\\.)*)"@sv', block)
            kind = re.search(r"motif-kind:(\w+)", block)
            out[m[1]] = {"label": re.sub(r"\\(.)", r"\1", label[1]), "kind": kind[1] if kind else None, "keys": []}
    for sid, motif in re.findall(r"^saying:(\S+) :hasMotif motif:(\S+) \.", text, re.M):
        if motif in out and sid in key_of:
            out[motif]["keys"].append(key_of[sid])
    return out


class Families:
    """The units, their vectors and the graph's motifs."""

    def __init__(self):
        self.d = d = Data()
        self.motifs = read_graph_motifs(d)
        ids, V = motif_vectors(d, self.motifs)
        self.mvec = dict(zip(ids, V))
        in_motif = {k for m in self.motifs.values() for k in m["keys"]}
        self.units = ([f"m:{i}" for i in sorted(self.motifs) if len(self.motifs[i]["keys"]) <= SMALL_MOTIF]
                      + [f"s:{k}" for k in d.keys if k not in in_motif])
        self.large = sorted(i for i in self.motifs if len(self.motifs[i]["keys"]) > SMALL_MOTIF)

    def vec(self, unit):
        kind, x = unit.split(":", 1)
        return self.mvec[x] if kind == "m" else self.d.vec(x)

    def text(self, unit, examples=2):
        kind, x = unit.split(":", 1)
        return motif_text(self.d, self.motifs[x], examples) if kind == "m" else self.d.line(x) + "\n"

    def keys(self, units):
        """The sayings of some units, motifs included."""
        return {k for u in units for k in (self.motifs[u[2:]]["keys"] if u[0] in "mc" else [u[2:]])}


FAMILY_RULES = """Du hittar familjer bland gamla väderordspråk och motiv. Ett motiv är en grupp ordspråk som delar en förutsägelse, en bild eller ett råd. En familj är bredare: en gemensam idé som flera motiv och ensamma ordspråk delar, fast de uttrycker den på olika sätt. Ordspråken står på originalspråket och, efter ||, på svenska.

Exempel: när det regnar i solsken säger folktron att något ovanligt händer någonstans: djävulen slår sin hustru, häxorna bakar pannkakor, en skräddare kommer till himlen, en sjöman kommer hem. Varje bild är ett eget motiv eller ett ensamt ordspråk, men alla förklarar samma sak. Det är familjen "Regn i solsken: något ovanligt händer".

Regler:
1. En familj delar en idé: en förklaring, en tro eller ett slags tecken med samma innebörd. Ett gemensamt ämne räcker ALDRIG: "handlar om vind", "om fåglar" eller "om januari" är inga familjer.
2. Samma helgondag, dag, månad eller årstid räcker inte.
3. Motsatta utfall hör inte till samma familj, och inte heller olika tecken med olika innebörd.
4. Ta bara med det som verkligen delar idén. Ett ordspråk som förutsäger väder hör inte till en familj av förklaringar bara för att det nämner samma väder.
5. En familj har minst två medlemmar med olika bilder eller formuleringar. Två ordspråk som säger samma sak på samma sätt är ett motiv, ingen familj.
6. De flesta ordspråk och motiv hör inte till någon familj. Hitta hellre få säkra familjer än många osäkra.
7. Etiketten är svensk och säger idén, i formen "Ämne: idé", till exempel "Regn i solsken: något ovanligt händer".
8. Typen är prediction när familjen delar en förutsägelse, image när den delar en bild eller förklaring, advice när den delar ett råd."""

FAMILY_TASK = """
Uppgift: nedan står små motiv (id m1, m2 …), ensamma ordspråk (s1, s2 …) och, som sammanhang, större motiv (c1, c2 …). Hitta familjer enligt reglerna: etikett, typ och medlemmarnas id. Ett id hör till högst en familj. Ett större motiv (c) får vara med i en familj men behöver inte. Finns ingen säker familj, svara med en tom lista."""

FAMILY_SCHEMA = obj(families=arr(obj(label=STR, kind=KIND, members=arr(STR))))
FAMILY_MERGE_TASK = """
Uppgift: familjerna nedan hittades i skilda omgångar, så samma familj kan finnas flera gånger.
merges: grupper av familje-id (minst två) som delar SAMMA idé enligt reglerna, med en gemensam etikett och typ. Slå inte ihop familjer med olika idéer, motsatta utfall eller bara samma ämne. Är du osäker: slå inte ihop."""
FAMILY_MERGE_SCHEMA = obj(merges=arr(obj(families=arr(STR), label=STR, kind=KIND)))


def family_candidates(_args):
    f = Families()
    X = np.stack([f.vec(u) for u in f.units])
    sims = X @ X.T
    np.fill_diagonal(sims, -1)
    near = np.argsort(-sims, axis=1, kind="stable")[:, :NEIGHBOURS]
    L = np.stack([f.mvec[i] for i in f.large])
    batches = []
    for batch in cut_batches(X, near):
        best = (X[batch] @ L.T).max(0)
        context = [f.large[j] for j in np.argsort(-best, kind="stable")[:CONTEXT_PER_BATCH]]
        # larger motifs whose label starts like two or more small motifs here ("Regn i solsken: …")
        prefix = Counter(f.motifs[f.units[i][2:]]["label"].split(":")[0] for i in batch
                         if f.units[i][0] == "m" and ":" in f.motifs[f.units[i][2:]]["label"])
        context += [i for i in f.large if prefix[f.motifs[i]["label"].split(":")[0]] > 1 and i not in context][:5]
        batches.append({"batch": len(batches), "units": [f.units[i] for i in batch], "context": context})
    (OUT / "family-batches.json").write_text(json.dumps(batches, ensure_ascii=False, indent=1), encoding="utf-8")
    small = sum(u[0] == "m" for u in f.units)
    print(f"units {len(f.units)} ({small} small motifs, {len(f.units) - small} lone sayings), "
          f"larger motifs {len(f.large)}, batches {len(batches)}")
    sun = {i for i, m in f.motifs.items() if m["label"].startswith("Regn i solsken")}
    for b in batches:
        hits = sum(u[2:] in sun for u in b["units"]) + len(sun & set(b["context"]))
        flag = f"  <- {hits} rain-in-sunshine motif(s)" if hits else ""
        print(f"{b['batch']:3} n={len(b['units']):3}{flag} | " + " / ".join(f.text(u, 0).strip()[:40] for u in b["units"][:60:20]))


def family_problems(answer, refs):
    members = [x for fam in answer["families"] for x in fam["members"]]
    out = [f"unknown id {x}" for x in set(members) if x not in refs]
    out += [f"id {x} in two families" for x, c in Counter(members).items() if c > 1]
    out += [f"family '{fam['label']}' has fewer than two members" for fam in answer["families"] if len(set(fam["members"])) < 2]
    out += [f"a family has no label" for fam in answer["families"] if not fam["label"].strip()]
    return out


def families(args):
    f = Families()
    batches = json.loads((OUT / "family-batches.json").read_text(encoding="utf-8"))
    chosen = [batches[int(i)] for i in args.batches.split(",")] if args.batches else batches
    state = {"batches": [b["batch"] for b in chosen], "families": {}}

    def one(b):
        refs = {}
        for u in b["units"]:
            refs[f"{u[0]}{sum(r[0] == u[0] for r in refs) + 1}"] = u
        refs |= {f"c{n}": f"c:{i}" for n, i in enumerate(b["context"], 1)}
        body = "".join(f"{r}: {f.text(u if u[0] != 'c' else 'm' + u[1:])}" for r, u in refs.items())
        prompt = FAMILY_TASK + "\n\n" + body
        return b, refs, ask_checked(f"family-{b['batch']:03}", prompt, FAMILY_SCHEMA, lambda a: family_problems(a, refs),
                                    rules=FAMILY_RULES, tolerate=1)

    for b, refs, answer in parallel(one, chosen):
        taken = set()
        for n, fam in enumerate(answer["families"], 1):
            units = sorted({refs[x] for x in fam["members"] if x in refs} - taken)
            if len(units) > 1 and fam["label"].strip():
                taken |= set(units)
                state["families"][f"b{b['batch']}-f{n}"] = {"label": fam["label"].strip(), "kind": fam["kind"], "units": units}
    family_save(args.run, state, f)


def family_save(run, state, f):
    state["responses"] = sorted({*state.get("responses", []), *USED})
    (OUT / f"family-state-{run}.json").write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
    sayings = len(f.keys(u for fam in state["families"].values() for u in fam["units"]))
    print(f"family-state-{run}: {len(state['families'])} families, {sayings} sayings in them")


def family_merge(args):
    f = Families()
    state = json.loads((OUT / f"family-state-{args.run}.json").read_text(encoding="utf-8"))
    ids = sorted(state["families"])
    if len(ids) < 2:
        return family_save(args.run, state, f)
    V = embed([state["families"][i]["label"] for i in ids])
    for n, i in enumerate(ids):
        c = np.mean([f.vec(u if u[0] != "c" else "m" + u[1:]) for u in state["families"][i]["units"]], axis=0)
        V[n] += c / np.linalg.norm(c)
    V /= np.linalg.norm(V, axis=1, keepdims=True)
    S = V @ V.T
    np.fill_diagonal(S, -1)
    near = {i: [ids[j] for j in np.argsort(-S[n], kind="stable")[:6] if S[n, j] > 0.75] for n, i in enumerate(ids)}
    left, sets = set(ids), []
    for i in ids:
        if i in left and near[i]:
            chosen, queue = [], [i]
            while queue and len(chosen) < 20:
                j = queue.pop(0)
                if j in left:
                    left.discard(j)
                    chosen.append(j)
                    queue += near[j]
            if len(chosen) > 1:
                sets.append(chosen)

    def one(members):
        refs = {f"f{n}": i for n, i in enumerate(members, 1)}
        prompt = FAMILY_MERGE_TASK + "\n\nFamiljer:\n" + "".join(
            f"{r}: {state['families'][i]['label']} ({state['families'][i]['kind']})\n"
            + "".join(f"   t.ex. {f.text(u if u[0] != 'c' else 'm' + u[1:], 1).splitlines()[0]}\n" for u in state["families"][i]["units"][:3])
            for r, i in refs.items())
        check = lambda a: [f"unknown family {x}" for g in a["merges"] for x in g["families"] if x not in refs]  # noqa: E731
        return refs, ask_checked("family-merge", prompt, FAMILY_MERGE_SCHEMA, check, rules=FAMILY_RULES)

    merged = 0
    for refs, a in parallel(one, sets):
        for g in a["merges"]:
            group = sorted({refs[x] for x in g["families"] if x in refs and refs[x] in state["families"]})
            if len(group) < 2:
                continue
            keep = state["families"][group[0]]
            for i in group[1:]:
                keep["units"] = sorted({*keep["units"], *state["families"].pop(i)["units"]})
                merged += 1
            if g["label"].strip():
                keep["label"], keep["kind"] = g["label"].strip(), g["kind"]
    print(f"{len(sets)} set(s) compared, {merged} families merged into another")
    family_save(args.run, state, f)


def family_proposal(args):
    """imports/grouping/families-proposal-<run>.md: every family for the owner, and the cost."""
    f = Families()
    state = json.loads((OUT / f"family-state-{args.run}.json").read_text(encoding="utf-8"))
    used = tokens(state["responses"])
    cost = {when: sum(i * pi + o * po for _, i, o, _ in used.values()) / 1e6 for when, (pi, po) in PRICES.items()}
    lines = [f"# Proposed families ({args.run})", "",
             f"{len(state['families'])} families from {len(state['batches'])} batch(es). "
             + "; ".join(f"{s}: {c} calls, {i} tokens in, {o} out" for s, (c, i, o, _) in used.items())
             + f". Cost: ${cost['until 2026-12-31']:.2f} (at the price until 2026-12-31).", ""]
    total = len(json.loads((OUT / "family-batches.json").read_text(encoding="utf-8")))
    if len(state["batches"]) < total:
        each = cost["until 2026-12-31"] / max(len(state["batches"]), 1)
        lines += [f"Full run estimate: {total} batches × ${each:.3f} plus about 15% for merging = "
                  f"${each * total * 1.15:.2f} before 2027-01-01, ${each * total * 1.15 * 2:.2f} after.", ""]
    for i, fam in sorted(state["families"].items(), key=lambda x: -len(f.keys(x[1]["units"]))):
        keys = f.keys(fam["units"])
        langs = Counter(f.d.sayings[k]["lang"] for k in keys if k in f.d.sayings)
        lines += [f"## {i}: {fam['label']} ({fam['kind']})", "",
                  f"{len(keys)} sayings in {len(langs)} languages ({', '.join(f'{l} {n}' for l, n in langs.most_common())}).", ""]
        for u in fam["units"]:
            if u[0] in "mc":
                m = f.motifs[u[2:]]
                lines.append(f"- Motif: {m['label']} ({len(m['keys'])} sayings), e.g. {f.d.sayings[m['keys'][0]]['sv'][:100]}")
            else:
                lines.append(f"- [{f.d.sayings[u[2:]]['lang']}] {f.d.sayings[u[2:]]['sv'][:140]}")
        lines.append("")
    path = OUT / f"families-proposal-{args.run}.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    print(f"{path}: {len(state['families'])} families; cost ${cost['until 2026-12-31']:.2f}")


def family_digest(args):
    """digests/parent-motifs-gemini.jsonl from the families the owner approved
    (imports/grouping/families-approved-<run>.json: {"approve": [family ids]})."""
    f = Families()
    state = json.loads((OUT / f"family-state-{args.run}.json").read_text(encoding="utf-8"))
    approval = json.loads((OUT / f"families-approved-{args.run}.json").read_text(encoding="utf-8"))
    approved = list(state["families"]) if approval["approve"] == "all" else approval["approve"]
    # The owner's corrections: {"merge": [[keep, gone]], "add": {family: [unit]}}; the first family keeps its label.
    for keep, gone in approval.get("merge", []):
        state["families"][keep]["units"] = sorted({*state["families"][keep]["units"], *state["families"][gone]["units"]})
        approved.remove(gone)
    for i, units in approval.get("add", {}).items():
        unknown = [u for u in units if u[2:] not in (f.d.sayings if u[0] == "s" else f.motifs)]
        if unknown:
            raise SystemExit(f"families-approved-{args.run}.json: unknown saying(s) or motif(s) {unknown}")
        state["families"][i]["units"] = sorted({*state["families"][i]["units"], *units})
    lines, names = [], set()
    for i in approved:
        fam = state["families"][i]
        children = sorted(u[2:] for u in fam["units"] if u[0] in "mc")
        in_children = f.keys(f"m:{c}" for c in children)
        direct = sorted(k for u in fam["units"] if u[0] == "s" for k in [u[2:]] if k not in in_children)
        plain = unicodedata.normalize("NFKD", fam["label"].lower()).encode("ascii", "ignore").decode()
        base = "fam-" + re.sub(r"[^a-z0-9]+", "-", plain).strip("-")[:50].strip("-")
        name, n = base, 2
        while name in names:
            name, n = f"{base}-{n}", n + 1
        names.add(name)
        lines.append({"parent": name, "label": fam["label"], "kind": fam["kind"], "by": "gemini",
                      "motifs": children, "unique_ids": direct})
    lines.sort(key=lambda e: e["parent"])
    path = DIGESTS / "parent-motifs-gemini.jsonl"
    path.write_bytes("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in lines).encode("utf-8"))
    print(f"{path.name}: {len(lines)} parent motifs")


# --- reporting -----------------------------------------------------------------------------


def tokens(names):
    """Per step: calls, input tokens, output tokens (thinking included), thinking tokens."""
    t = defaultdict(lambda: [0, 0, 0, 0])
    for name in names:
        u = json.loads((RESPONSES / name).read_text(encoding="utf-8"))["response"].get("usageMetadata", {})
        think = u.get("thoughtsTokenCount", 0)
        for i, v in enumerate((1, u.get("promptTokenCount", 0), u.get("candidatesTokenCount", 0) + think, think)):
            t[name.split("-")[0]][i] += v
    return dict(t)


def show(args):
    d = Data()
    state = load(args.run, d)
    per = Counter(k for m in state["motifs"].values() for k in m["keys"]) + Counter(k for v in state["joins"].values() for k in v)
    placed = len(per)
    print(f"{len(state['sayings'])} sayings: {placed} in a motif, {len(state['alone'])} alone; "
          f"{sum(per.values()) / max(placed, 1):.2f} motifs per placed saying, spread {dict(sorted(Counter(per.values()).items()))}")
    print("kinds", dict(Counter(m["kind"] for m in state["motifs"].values())))
    names = list(state["responses"])
    kinds_file = OUT / f"kinds-{args.run}.json"
    if kinds_file.exists():
        names += json.loads(kinds_file.read_text(encoding="utf-8"))["responses"]
    used = tokens(names)
    for step, (c, i, o, th) in used.items():
        print(f"{step}: {c} calls, {i} in, {o} out (of which {th} thinking)")
    for when, (pi, po) in PRICES.items():
        print(f"cost at the price {when}: ${sum(i * pi + o * po for _, i, o, _ in used.values()) / 1e6:.3f}")
    if args.motifs:
        label = lambda i: (state["motifs"].get(i) or d.dated[i])["label"]  # noqa: E731
        for i, m in sorted(state["motifs"].items(), key=lambda x: (-len(x[1]["keys"]), x[0])):
            print(f"\n{i} [{m['kind']}] {m['label']} ({len(m['keys'])}: {dict(Counter(d.sayings[k]['lang'] for k in m['keys']))})")
            for k in m["keys"][:args.members]:
                print(f"    {k} {d.line(k)}")
        print("\nJOINS")
        for m, keys in state["joins"].items():
            print(f"{m}: {label(m)}")
            for k in keys[:args.members]:
                print(f"    {k} {d.line(k)}")
        print("\nCONTRADICTIONS")
        for a, b in state["contradictions"]:
            print(f"  {label(a)}  <->  {label(b)}")
        print("\nALONE")
        for k in state["alone"]:
            print(f"    {k} {d.line(k)}")


def digest(args):
    """Write the run's result as digests/undated-motifs-gemini.jsonl, which vaderlore-import reads and checks."""
    d = Data()
    state = load(args.run, d)
    found = json.loads((OUT / f"kinds-{args.run}.json").read_text(encoding="utf-8"))["kinds"]
    names = {}
    for i, m in sorted(state["motifs"].items(), key=lambda x: (x[1]["label"], x[0])):
        plain = unicodedata.normalize("NFKD", m["label"].lower()).encode("ascii", "ignore").decode()
        base = "odat-" + re.sub(r"[^a-z0-9]+", "-", plain).strip("-")[:50].strip("-")
        name, n = base, 2
        while name in names.values() or name in d.dated:
            name, n = f"{base}-{n}", n + 1
        names[i] = name
    lines = [{"motif": names[i], "label": m["label"], "kind": m["kind"], "unique_ids": m["keys"]} for i, m in state["motifs"].items()]
    lines.sort(key=lambda e: e["motif"])
    lines += [{"join": m, "unique_ids": keys} for m, keys in sorted(state["joins"].items())]
    kind = {m: d.dated[m]["kind"] or found.get(m) for m in d.dated} | {names[i]: m["kind"] for i, m in state["motifs"].items()}
    pairs = {tuple(sorted(names.get(x, x) for x in p)) for p in state["contradictions"]}
    corrections = OUT / f"corrections-{args.run}.json"  # the owner's, by final motif id
    if corrections.exists():
        c = json.loads(corrections.read_text(encoding="utf-8"))
        by_id = {e["motif"]: e for e in lines if "motif" in e}
        into = {gone: keep for keep, gone in c["merge"]}  # the first motif keeps its id and label
        for gone, keep in into.items():
            by_id[keep]["unique_ids"] = sorted({*by_id[keep]["unique_ids"], *by_id[gone]["unique_ids"]})
            lines.remove(by_id[gone])
        dropped = {tuple(sorted(p)) for p in c["drop_contradictions"]}
        if dropped - pairs:
            raise SystemExit(f"{corrections.name}: no such contradiction: {dropped - pairs}")
        pairs = {tuple(sorted(into.get(x, x) for x in p)) for p in (pairs - dropped) | {tuple(p) for p in c["add_contradictions"]}}
        pairs = {p for p in pairs if p[0] != p[1]}
    lines += [{"contradicts": list(p)} for p in sorted(pairs) if all(kind.get(x) == "prediction" for x in p)]
    lines += [{"motif_kind": m, "kind": k} for m, k in sorted(found.items())]
    placed = {k for e in lines for k in e.get("unique_ids", [])}
    lines += [{"alone": k} for k in d.pool if k not in placed]
    path = DIGESTS / "undated-motifs-gemini.jsonl"
    path.write_bytes("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in lines).encode("utf-8"))
    print(f"{path.name}: {dict(Counter(next(iter(e)) for e in lines))}")
    show(args)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("command", choices=["candidates", "gemini", "merge", "loners", "kinds", "triage", "show", "digest",
                                       "family-candidates", "families", "family-merge", "family-proposal", "family-digest"])
    p.add_argument("--run", default="pilot", help="name of the run's state file")
    p.add_argument("--batches", help="batch numbers, comma-separated (default: all)")
    p.add_argument("--limit", type=int, help="kinds: only the first N motifs")
    p.add_argument("--motifs", action="store_true", help="show: list the motifs")
    p.add_argument("--members", type=int, default=6)
    args = p.parse_args()
    RESPONSES.mkdir(parents=True, exist_ok=True)
    (OUT / ".gitignore").write_text("emb.npz\n", encoding="utf-8")
    DATED_IDS.update(read_dated())
    globals()[args.command.replace("-", "_")](args)


if __name__ == "__main__":
    main()
