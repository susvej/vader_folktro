# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy", "scikit-learn", "httpx"]
# ///
"""Trial: group the undated sayings with a free local embedding model (Ollama bge-m3).

Reads the graph (read-only), embeds each ungrouped saying's Swedish text, clusters,
and writes results to the scratchpad. Changes nothing in the project.
Usage: uv run local_group_trial.py <repo_root> <out_dir> [threshold]
"""
import json, re, sys, time
from pathlib import Path
import httpx, numpy as np
from sklearn.cluster import AgglomerativeClustering

root, out = Path(sys.argv[1]), Path(sys.argv[2])
thr = float(sys.argv[3]) if len(sys.argv) > 3 else 0.15
out.mkdir(parents=True, exist_ok=True)

def lit(pred, txt):
    m = re.search(rf':{pred} "((?:[^"\\]|\\.)*)"@(\w+)', txt)
    return (m.group(1).replace('\\"', '"'), m.group(2)) if m else (None, None)

sayings = {}
for f in (root / "graph/sayings").rglob("*.ttl"):
    t = f.read_text(encoding="utf8")
    m = re.search(r"^saying:(\S+)\s*\n\s+a :Saying", t, re.M)
    if not m:
        continue
    text, lang = lit("hasText", t)
    sv, _ = lit("swedishText", t)
    sayings[m.group(1)] = {"lang": lang, "text": text, "sv": sv or text}

motif_of, labels = {}, {}
mt = (root / "graph/variants/motifs.ttl").read_text(encoding="utf8")
for s, mo in re.findall(r"^saying:(\S+) :hasMotif motif:(\S+) \.", mt, re.M):
    motif_of.setdefault(s, []).append(mo)
for mo, lab in re.findall(r'^motif:(\S+)\s*\n\s+a :Motif ;\s*\n\s+rdfs:label "((?:[^"\\]|\\.)*)"@sv', mt, re.M):
    labels[mo] = lab
dated = lambda mo: not re.fullmatch(r"m\d+", mo)
ung = [s for s in sayings if not any(dated(m) for m in motif_of.get(s, []))]
grp = [s for s in sayings if s not in set(ung)]
print(f"sayings {len(sayings)}, in dated motifs {len(grp)}, to group {len(ung)}")

cache = out / "emb.npz"
ids = ung + grp
if cache.exists() and list(np.load(cache)["ids"]) == ids:
    E = np.load(cache)["E"]
else:
    E, t0 = [], time.time()
    with httpx.Client(timeout=600) as c:
        for i in range(0, len(ids), 64):
            batch = [sayings[s]["sv"] for s in ids[i:i + 64]]
            r = c.post("http://localhost:11434/api/embed", json={"model": "bge-m3", "input": batch})
            r.raise_for_status()
            E.extend(r.json()["embeddings"])
            if i % 1280 == 0:
                print(f"  embedded {i}/{len(ids)} ({time.time()-t0:.0f}s)", flush=True)
    E = np.asarray(E, dtype=np.float32)
    np.savez(cache, E=E, ids=np.array(ids))
    print(f"embedding took {time.time()-t0:.0f}s")
E /= np.linalg.norm(E, axis=1, keepdims=True)
Eu, Eg = E[: len(ung)], E[len(ung):]

# 1. Cluster the ungrouped sayings among themselves.
lab = AgglomerativeClustering(n_clusters=None, metric="cosine", linkage="average",
                              distance_threshold=thr).fit_predict(Eu)
clusters = {}
for s, l in zip(ung, lab):
    clusters.setdefault(int(l), []).append(s)
multi = sorted((v for v in clusters.values() if len(v) > 1), key=len, reverse=True)
alone = sum(1 for v in clusters.values() if len(v) == 1)
cross = sum(1 for v in multi if len({sayings[s]["lang"] for s in v}) > 1)
print(f"threshold {thr}: {len(multi)} groups of 2+ ({cross} cross-language), "
      f"{sum(map(len, multi))} sayings grouped, {alone} alone")

# 2. Candidates to join an existing dated motif: nearest dated-motif member.
gm = [next(m for m in motif_of[s] if dated(m)) for s in grp]
sim = Eu @ Eg.T
best = sim.argmax(1)
bestsim = sim[np.arange(len(ung)), best]
joins = [(float(bestsim[i]), ung[i], gm[best[i]]) for i in range(len(ung)) if bestsim[i] >= 1 - thr]
print(f"join candidates (sim >= {1-thr:.2f} to a dated motif member): {len(joins)}")

with open(out / "groups.jsonl", "w", encoding="utf8") as f:
    for v in multi:
        f.write(json.dumps([{"id": s, **sayings[s]} for s in v], ensure_ascii=False) + "\n")
with open(out / "joins.jsonl", "w", encoding="utf8") as f:
    for sc, s, mo in sorted(joins, reverse=True):
        f.write(json.dumps({"sim": round(sc, 3), "id": s, "sv": sayings[s]["sv"], "lang": sayings[s]["lang"],
                            "motif": mo, "motif_label": labels.get(mo)}, ensure_ascii=False) + "\n")
