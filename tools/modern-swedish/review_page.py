"""Story 3.10: january-review.html, a local page where the owner corrects the January texts.

    uv run python tools/modern-swedish/review_page.py

The page keeps what is typed in the browser and downloads january-corrections.json; put that file
in research/modern-swedish/ and run january.py, then to_graph.py."""
import json

from pilot import OUT, read

PAGE = """<!doctype html>
<html lang="sv"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Granska januari</title>
<style>
body{font:17px/1.45 system-ui,sans-serif;max-width:46rem;margin:0 auto;padding:1rem 1rem 6rem;color:#1c2733;background:#f5f7fa}
article{background:#fff;border:1px solid #d5dde6;border-radius:8px;padding:1rem;margin:1rem 0}
article.ok{border-color:#2e7d4f;border-width:2px} article.changed{border-left:6px solid #c77700}
h2{font-size:1rem;margin:0 0 .3rem;color:#4a6076} .saying{font-size:1.15rem;margin:.2rem 0}
.meta{color:#5b6b7c;font-size:.9rem;margin:.2rem 0}
label{display:block;font-weight:600;margin-top:.7rem;font-size:.9rem}
textarea{width:100%;box-sizing:border-box;font:inherit;padding:.4rem;border:1px solid #b9c5d2;border-radius:6px}
.check{display:flex;gap:.5rem;align-items:center}
footer{position:fixed;bottom:0;left:0;right:0;background:#fff;border-top:1px solid #d5dde6;padding:.7rem;text-align:center}
button{font:inherit;padding:.4rem 1rem;margin:0 .3rem}
</style>
<h1>Januari 2027: granska 31 ordspråk</h1>
<p>Ändra direkt i rutorna. Ett tomt fält visas inte på sajten. Kryssa i ”Godkänd” när ett ordspråk
är klart. Det du skriver sparas i den här webbläsaren. Tryck till sist på <b>Ladda ner</b> och ge mig filen.</p>
<main></main>
<footer><span id="count"></span> <button id="save">Ladda ner rättelser</button> <button id="copy">Kopiera</button></footer>
<script>
const DATA = /*DATA*/, KEY = "january-2027-review";
let state = {};
try { state = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) {}
const FIELDS = [["modern", "Modern svenska"], ["words", "Ordförklaringar (en per rad)"],
  ["explanation", "Förklaring"], ["note", "Din kommentar till mig"]];
const main = document.querySelector("main");
function el(tag, text, cls) { const e = document.createElement(tag); if (text) e.textContent = text; if (cls) e.className = cls; return e; }
function output() {
  const out = {};
  for (const d of DATA) {
    const s = state[d.id]; if (!s) continue;
    const o = {};
    for (const k of ["modern", "explanation", "note"]) if (s[k] !== undefined && s[k] !== d[k]) o[k] = s[k].trim();
    if (s.words !== undefined && s.words !== d.words) o.wordNotes = s.words.split("\\n").map(x => x.trim()).filter(x => x);
    if (s.ok) o.ok = true;
    if (Object.keys(o).length) out[d.id] = o;
  }
  return out;
}
function refresh() {
  const out = output(), all = Object.values(out);
  for (const d of DATA) {
    const a = document.getElementById(d.id), o = out[d.id] || {};
    a.classList.toggle("ok", !!o.ok);
    a.classList.toggle("changed", Object.keys(o).some(k => k !== "ok"));
  }
  document.getElementById("count").textContent = all.filter(o => o.ok).length + " av " + DATA.length + " godkända";
}
function set(id, k, v) { (state[id] ||= {})[k] = v; try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {} refresh(); }
for (const d of DATA) {
  const a = el("article"); a.id = d.id;
  a.append(el("h2", d.date + (d.day ? " · " + d.day : "")), el("p", d.wording, "saying"));
  if (d.translation) a.append(el("p", "Översättning på sajten: " + d.translation, "meta"));
  if (d.comment) a.append(el("p", "Kommentar på sajten: " + d.comment, "meta"));
  if (d.interpretation) a.append(el("p", "Förklaringen innehåller vår egen tolkning.", "meta"));
  for (const [k, name] of FIELDS) {
    const label = el("label", name), box = el("textarea");
    box.rows = k === "modern" || k === "explanation" ? 3 : 2;
    box.value = state[d.id]?.[k] ?? d[k];
    box.oninput = () => set(d.id, k, box.value);
    label.append(box); a.append(label);
  }
  const label = el("label", "", "check"), tick = el("input"); tick.type = "checkbox"; tick.checked = !!state[d.id]?.ok;
  tick.onchange = () => set(d.id, "ok", tick.checked);
  label.append(tick, "Godkänd"); a.append(label); main.append(a);
}
refresh();
const text = () => JSON.stringify(output(), null, 1);
document.getElementById("save").onclick = () => {
  const link = el("a"); link.href = URL.createObjectURL(new Blob([text()], {type: "application/json"}));
  link.download = "january-corrections.json"; link.click();
};
document.getElementById("copy").onclick = () => navigator.clipboard.writeText(text());
</script></html>
"""


def main():
    source = {r["id"]: r for r in read(OUT / "january-input.jsonl")}
    data = []
    for r in read(OUT / "january.jsonl"):
        s = source[r["id"]]
        data.append({"id": r["id"], "date": f"{int(r['on'][8:])} januari", "day": s.get("day", ""),
                     "wording": s["wording"], "translation": s["text"] if s["lang"] != "sv" else "",
                     "comment": s.get("comment", ""), "modern": r["modern"], "words": "\n".join(r["wordNotes"]),
                     "explanation": r["explanation"], "interpretation": r["interpretation"], "note": ""})
    page = PAGE.replace("/*DATA*/", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    (OUT / "january-review.html").write_text(page, encoding="utf-8", newline="\n")
    print(len(data), "sayings")


if __name__ == "__main__":
    main()
