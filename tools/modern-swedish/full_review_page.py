"""Story 3.10: full-review.html, a local page to review the Swedish sayings outside January.

    uv run python tools/modern-swedish/full_review_page.py

Shows what graph/modern/sayings.ttl puts on the site, plus what was left out. The page keeps what
is typed in the browser and downloads full-corrections.json, which holds only the changes:
{id: {modern, wordNotes, explanation, interpretation, note, ok}}."""
import json

from rdflib import Graph, Namespace

from full_build import WRONG, WRONG_SAMPLE, explanations
from pilot import OUT, ROOT, read

V = Namespace("https://example.org/vaderlore/")

PAGE = """<!doctype html>
<html lang="sv"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Granska modern svenska</title>
<style>
body{font:16px/1.45 system-ui,sans-serif;max-width:50rem;margin:0 auto;padding:1rem 1rem 7rem;color:#1c2733;background:#f5f7fa}
article{background:#fff;border:1px solid #d5dde6;border-radius:8px;padding:1rem;margin:1rem 0}
article.ok{border-color:#2e7d4f;border-width:2px} article.changed{border-left:6px solid #c77700}
.saying{font-size:1.15rem;margin:.2rem 0} .meta{color:#5b6b7c;font-size:.9rem;margin:.2rem 0}
.warn{color:#8a4b00;font-weight:600}
label{display:block;font-weight:600;margin-top:.7rem;font-size:.9rem}
textarea,input[type=search],select{box-sizing:border-box;font:inherit;padding:.4rem;border:1px solid #b9c5d2;border-radius:6px}
textarea{width:100%}
.check{display:flex;gap:.5rem;align-items:center}
.bar{display:flex;flex-wrap:wrap;gap:.5rem;align-items:center} .bar input[type=search]{flex:1;min-width:12rem}
footer{position:fixed;bottom:0;left:0;right:0;background:#fff;border-top:1px solid #d5dde6;padding:.6rem;text-align:center}
button{font:inherit;padding:.35rem .9rem;margin:.1rem .2rem}
</style>
<h1>Modern svenska: granska ordspråken</h1>
<p>Ändra direkt i rutorna. Ett tomt fält visas inte på sajten. Kryssa i ”Godkänd” när ett ordspråk är
klart. Du behöver inte gå igenom alla. Det du skriver sparas i den här webbläsaren. Tryck på
<b>Ladda ner rättelser</b> när du vill, och ge mig filen.</p>
<div class="bar">
<select id="filter">
<option value="attention">Behöver dig: utan förklaring eller fel översättning</option>
<option value="all">Alla</option>
<option value="old">Före 1800</option>
<option value="interpretation">Förklaringar med vår tolkning</option>
<option value="words">Med ordförklaringar</option>
<option value="explained">Med förklaring</option>
<option value="mine">Ändrade eller godkända av mig</option>
</select>
<input type="search" id="search" placeholder="Sök i alla texter">
</div>
<p class="meta" id="found"></p>
<main></main>
<p class="bar"><button id="prev">Föregående</button> <span id="page"></span> <button id="next">Nästa</button></p>
<footer><span id="count"></span> <button id="save">Ladda ner rättelser</button>
<button id="load">Läs in en tidigare fil</button><input type="file" id="file" accept=".json" hidden></footer>
<script>
const DATA = /*DATA*/, KEY = "full-modern-review", SIZE = 25;
let state = {}, page = 0, list = [], stored = true;
try { state = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { stored = false; }
const $ = id => document.getElementById(id);
const FIELDS = [["modern", "Modern svenska"], ["words", "Ordförklaringar (en per rad)"],
  ["explanation", "Förklaring"], ["note", "Din kommentar till mig"]];
const byId = new Map(DATA.map(d => [d.id, d]));
function el(tag, text, cls) { const e = document.createElement(tag); if (text) e.textContent = text; if (cls) e.className = cls; return e; }
function changes(id) {
  const d = byId.get(id), s = state[id], o = {};
  if (!d || !s) return o;
  for (const k of ["modern", "explanation", "note"]) if (s[k] !== undefined && s[k].trim() !== d[k]) o[k] = s[k].trim();
  if (s.words !== undefined && s.words.trim() !== d.words) o.wordNotes = s.words.split("\\n").map(x => x.trim()).filter(x => x);
  if (s.interpretation !== undefined && s.interpretation !== d.interpretation) o.interpretation = s.interpretation;
  if (s.ok) o.ok = true;
  return o;
}
function output() {
  const out = {};
  for (const id of Object.keys(state)) { const o = changes(id); if (Object.keys(o).length) out[id] = o; }
  return out;
}
function mark(a) {
  const o = changes(a.id);
  a.classList.toggle("ok", !!o.ok);
  a.classList.toggle("changed", Object.keys(o).some(k => k !== "ok"));
}
function count() {
  const all = Object.values(output()), ok = all.filter(o => o.ok).length;
  const changed = all.filter(o => Object.keys(o).some(k => k !== "ok")).length;
  $("count").textContent = ok + " godkända, " + changed + " ändrade" + (stored ? "" : " (SPARAS INTE, ladda ner ofta)");
}
function set(a, k, v) {
  (state[a.id] ||= {})[k] = v;
  try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) { stored = false; }
  mark(a); count();
}
function card(d) {
  const a = el("article"); a.id = d.id;
  a.append(el("p", d.wording, "saying"), el("p", [d.year, d.source].filter(x => x).join(" · "), "meta"));
  const link = el("a", "Visa på sajten", "meta"); link.target = "_blank";
  link.href = "https://vader.vejdemo.se/saying/" + d.id + "/"; a.append(link);
  if (d.rejected) a.append(el("p", "Översättningen visas inte, den bedömdes som fel: " + d.rejected, "meta warn"));
  if (d.why) a.append(el("p", "Ingen förklaring: " + d.why, "meta warn"));
  for (const [k, name] of FIELDS) {
    const label = el("label", name), box = el("textarea"), hint = el("span", "", "meta");
    box.rows = k === "modern" || k === "explanation" ? 3 : 2;
    box.value = state[d.id]?.[k] ?? d[k];
    const words = () => {
      if (k !== "explanation") return;
      const n = box.value.split(/\\s+/).filter(x => x).length;
      hint.textContent = n > 40 ? n + " ord, högst 40" : ""; hint.className = "meta warn";
    };
    box.oninput = () => { set(a, k, box.value); words(); };
    words(); label.append(box, hint); a.append(label);
  }
  for (const [k, name] of [["interpretation", "Förklaringen innehåller vår egen tolkning"], ["ok", "Godkänd"]]) {
    const label = el("label", "", "check"), tick = el("input"); tick.type = "checkbox";
    tick.checked = !!(state[d.id]?.[k] ?? d[k]);
    tick.onchange = () => set(a, k, tick.checked);
    label.append(tick, name); a.append(label);
  }
  mark(a); return a;
}
const TESTS = {
  attention: d => d.why || d.rejected, all: () => true, old: d => +d.year > 0 && +d.year < 1800,
  interpretation: d => d.interpretation, words: d => d.words, explained: d => d.explanation,
  mine: d => Object.keys(changes(d.id)).length
};
function show() {
  const pages = Math.max(1, Math.ceil(list.length / SIZE));
  page = Math.min(Math.max(page, 0), pages - 1);
  document.querySelector("main").replaceChildren(...list.slice(page * SIZE, (page + 1) * SIZE).map(card));
  $("found").textContent = list.length + " ordspråk";
  $("page").textContent = "Sida " + (page + 1) + " av " + pages;
  count();
}
function filter() {
  const test = TESTS[$("filter").value], q = $("search").value.trim().toLowerCase();
  list = DATA.filter(d => test(d) && (!q || [d.wording, d.modern, d.words, d.explanation, d.id].join(" ").toLowerCase().includes(q)));
  page = 0; show();
}
$("filter").onchange = filter; $("search").oninput = filter;
$("prev").onclick = () => { page--; show(); scrollTo(0, 0); };
$("next").onclick = () => { page++; show(); scrollTo(0, 0); };
$("save").onclick = () => {
  const link = el("a");
  link.href = URL.createObjectURL(new Blob([JSON.stringify(output(), null, 1)], {type: "application/json"}));
  link.download = "full-corrections.json"; link.click();
};
$("load").onclick = () => $("file").click();
$("file").onchange = async () => {
  try {
    for (const [id, o] of Object.entries(JSON.parse(await $("file").files[0].text()))) {
      const s = (state[id] ||= {});
      Object.assign(s, o);
      if (o.wordNotes) { s.words = o.wordNotes.join("\\n"); delete s.wordNotes; }
    }
    try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) { stored = false; }
    show();
  } catch (e) { alert("Filen kunde inte läsas."); }
  $("file").value = "";
};
filter();
</script></html>
"""


def main():
    graph = Graph().parse(ROOT / "graph" / "modern" / "sayings.ttl")
    source = {r["id"]: r for r in read(OUT / "full-input.jsonl")}
    gemini = {r["id"]: r["modern"] for r in read(OUT / "full-gemini.jsonl")}
    sample = json.loads((OUT / "full-sample.json").read_text(encoding="utf-8"))
    wrong = {sample[n] for n in WRONG_SAMPLE} | {i for i in source if i.startswith(tuple(WRONG))}
    flagged = json.loads((OUT / "full-flagged.json").read_text(encoding="utf-8"))
    found, unknown = explanations(flagged)
    data = []
    for saying, row in source.items():
        node = V["saying/" + saying]
        value = lambda name: str(graph.value(node, V[name]) or "")
        why = unknown.get(saying, "") if saying in flagged else ""
        if saying in flagged and saying not in found and not why:
            why = "Markerad för förklaring, men ingen skrevs."
        data.append({"id": saying, "wording": row["text"], "year": row.get("year", ""),
                     "source": row.get("source", ""), "modern": value("modernText"),
                     "words": "\n".join(sorted(map(str, graph.objects(node, V.wordNote)))),
                     "explanation": value("explanationText"),
                     "interpretation": bool(graph.value(node, V.explanationIsInterpretation)),
                     "rejected": gemini.get(saying, "") if saying in wrong else "", "why": why, "note": ""})
    data.sort(key=lambda d: not (d["why"] or d["rejected"]))
    page = PAGE.replace("/*DATA*/", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    (OUT / "full-review.html").write_text(page, encoding="utf-8", newline="\n")
    print(len(data), "sayings;", sum(bool(d["why"]) for d in data), "without explanation;",
          sum(bool(d["rejected"]) for d in data), "rejected;", sum(bool(d["modern"]) for d in data), "modern;",
          sum(bool(d["explanation"]) for d in data), "explanations")


if __name__ == "__main__":
    main()
