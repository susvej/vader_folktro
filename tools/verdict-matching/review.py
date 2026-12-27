"""The owner's review of the further matches, new findings and new tiers (story 4.6).

    uv run python tools/verdict-matching/review.py          # the page, at http://127.0.0.1:8766
    uv run python tools/verdict-matching/review.py apply    # write the confirmed rows

The page saves every click in review-decisions.json. ``apply`` turns only the confirmed rows
into importer records and tiers; then run vaderlore-import-verdicts, vaderlore-outcomes and
vaderlore-check.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from datetime import date
from http.server import BaseHTTPRequestHandler, HTTPServer

from vaderlore import import_verdicts as iv
from vaderlore.graph import load, vocab

RESEARCH = iv.DEFAULT_INPUT.parent
DECISIONS = RESEARCH / "review-decisions.json"
CONFIRMER = "Susanne"
PORT = 8766
READ_ON = "2026-12-27"  # when the search's pages were read
NEW_WORKS = ("G8", "G9", "G10", "G11", "G12", "E21", "E22")
VALUE_SV = {"stammer": "Stämmer", "stammer-delvis": "Stämmer delvis", "stammer-inte": "Stämmer inte",
            "kan-ej-avgoras": "Kan ej avgöras"}


def lines(path) -> list[dict]:
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def decisions() -> dict:
    empty = {"tiers": {}, "findings": {}, "matches": {}}
    return empty | (json.loads(DECISIONS.read_text(encoding="utf-8")) if DECISIONS.is_file() else {})


def match_key(p: dict) -> str:
    return f"{p['row']}|{p['saying']}"


def originals() -> dict[str, str]:
    loaded = load()
    v = vocab(loaded.base)
    return {str(s).rsplit("/", 1)[-1]: " / ".join(sorted(str(t) for t in loaded.data.objects(s, v.hasText)))
            for s in loaded.data.subjects(v.hasText) if "/saying/" in str(s)}


# --- the page -------------------------------------------------------------------------------

def buttons(kind: str, key: str, options: dict[str, str], chosen: str | None) -> str:
    return "".join(
        f'<button data-kind="{kind}" data-key="{html.escape(key)}" data-value="{v}"'
        f'{" class=on" if chosen == v else ""}>{label}</button>' for v, label in options.items())


def page(texts: dict[str, str]) -> str:
    e, d = html.escape, decisions()
    records = lines(iv.DEFAULT_INPUT)
    survey = iv.read_survey(iv.DEFAULT_SURVEY)
    out = ["<h1>Granskning: nya källor, fynd och träffar</h1>",
           "<p>Bara det du säger ja till går in i grafen. Varje klick sparas. Kör sedan "
           "<code>review.py apply</code>.</p>", "<h2>1. Källornas trovärdighet</h2>"]
    for sid in NEW_WORKS:
        row = survey[sid]
        out.append(f'<div class=item><b>{sid}</b> <a href="{e(row.url)}">{e(row.url)}</a><br>'
                   f"Förslag: <b>{row.tier.upper()}</b>. {e(row.reason)}<br>"
                   + buttons("tiers", sid, {"t1": "T1", "t2": "T2", "t3": "T3", "no": "Använd inte"},
                             d["tiers"].get(sid)) + "</div>")
    out.append("<h2>2. Fynd för de schemalagda ordspråken</h2>")
    externals = [r for r in records if r.get("kind") == "external" and r["key"].startswith("S46-")]
    for ours in (r for r in records if r.get("kind") == "ours" and r.get("rests_on", [""])[0].startswith("S46-")):
        sid = ours["saying"]
        found = "".join(f'<li>{r["work"]}: {e(r["finding"])}<br><q>{e(r["quote"])}</q> '
                        f'<a href="{e(r["url"])}">sidan</a></li>' for r in externals if r["saying"] == sid)
        out.append(f'<div class=item><b>{e(texts.get(sid, sid))}</b><ul>{found}</ul>'
                   f'Vår bedömning (utkast): <b>{VALUE_SV[ours["value"]]}</b><br>Ordagrant: {e(ours["literal_claim"])}<br>'
                   f'Testbart: {e(ours["testable_claim"])}<br>{e(ours["comment"])}<br><i>Osäkerhet: {e(ours["uncertainty"])}</i><br>'
                   + buttons("findings", sid, {"yes": "Ja", "no": "Nej"}, d["findings"].get(sid)) + "</div>")
    out.append("<h2>3. Fler ordspråk för tidigare bedömningar</h2>"
               "<p>Ja betyder: ordspråket säger samma sak som påståendet, så källans bedömning visas på det.</p>")
    proposals = lines(RESEARCH / "match-proposals.jsonl")
    for row in dict.fromkeys(p["row"] for p in proposals):
        mine = [p for p in proposals if p["row"] == row]
        findings = "".join(f"<li>{VALUE_SV.get(r['value'], r['value'])} ({r['work']}): {e(r['finding'])}</li>"
                           for r in records if r.get("kind") == "external" and r["key"] in mine[0]["keys"])
        out.append(f"<h3>{row}: {e(mine[0]['claim'])}</h3><ul>{findings}</ul>"
                   f'<button data-all="{row}">Ja till alla obesvarade</button>')
        for p in mine:
            original = texts.get(p["saying"], "")
            extra = f"<br><small>{e(original)}</small>" if original != p["text"] else ""
            out.append(f'<div class=item data-row="{row}">{e(p["text"])}{extra}<br>'
                       + buttons("matches", match_key(p), {"yes": "Ja", "no": "Nej"}, d["matches"].get(match_key(p)))
                       + "</div>")
    return f"""<!doctype html><html lang=sv><meta charset=utf-8><title>Granskning 4.6</title>
<style>body{{font:16px/1.4 system-ui;max-width:52rem;margin:auto;padding:1rem}}.item{{border-top:1px solid #ccc;padding:.6rem 0}}
button{{margin:.3rem .3rem 0 0;padding:.2rem .9rem}}button.on{{background:#14532d;color:#fff}}small{{color:#555}}</style>
{"".join(out)}
<script>
async function save(b){{
  const r = await fetch("/decide", {{method:"POST", body:JSON.stringify(b.dataset)}});
  if(!r.ok) return alert("Kunde inte spara");
  b.parentElement.querySelectorAll("button[data-value]").forEach(x=>x.classList.toggle("on", x===b));
}}
document.addEventListener("click", async ev=>{{
  const b = ev.target.closest("button"); if(!b) return;
  if(b.dataset.all){{
    for(const item of document.querySelectorAll(`.item[data-row="${{b.dataset.all}}"]`))
      if(!item.querySelector(".on")) await save(item.querySelector('[data-value="yes"]'));
  }} else await save(b);
}});
</script>"""


def serve() -> None:
    texts = originals()

    class Handler(BaseHTTPRequestHandler):
        def reply(self, status: int, body: str = "") -> None:
            data = body.encode()
            self.send_response(status)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self) -> None:
            self.reply(200, page(texts)) if self.path == "/" else self.reply(404)

        def do_POST(self) -> None:
            # Only this page may decide: the host and origin checks keep other sites out.
            host = f"127.0.0.1:{PORT}"
            if self.headers.get("Host") != host or self.headers.get("Origin") != f"http://{host}":
                return self.reply(403)
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            d = decisions()
            d[body["kind"]][body["key"]] = body["value"]
            DECISIONS.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
            self.reply(204)

        def log_message(self, *args) -> None:
            pass

    print(f"http://127.0.0.1:{PORT}  (Ctrl+C stops)")
    # One request at a time, so two quick clicks cannot overwrite each other's answer.
    HTTPServer(("127.0.0.1", PORT), Handler).serve_forever()


# --- applying ---------------------------------------------------------------------------------

def unapplied(records: list[dict]) -> list[dict]:
    """The records as they were before any ``apply``: the matches it added are gone and the
    search's findings and our drafts on them are waiting again."""
    added = {r["key"] for r in records if r.get("kind") == "external" and r.get("confirmed_by") and r["row"] != "S46"
             or "-m-" in r.get("key", "")}
    records = [r for r in records if r.get("key") not in added]
    for r in records:
        if r.get("kind") == "external" and r["row"] == "S46":
            r["status"] = "proposed"
            r.pop("confirmed_by", None)
        elif r.get("kind") == "ours":
            found = [x["key"] for x in records if x.get("saying") == r["saying"] and x.get("row") == "S46"]
            if found:
                r |= {"status": "proposed", "rests_on": found}
                r.pop("reviewed_by", None)
            else:
                r["rests_on"] = [k for k in r["rests_on"] if k not in added]
    return records


def apply(records: list[dict], proposals: list[dict], survey_text: str, d: dict) -> tuple[list[dict], str, dict]:
    """The records and survey table with only the confirmed decisions written in."""
    counts = {"tiers": 0, "findings": 0, "matches": 0, "waiting for a tier": 0, "already shown by the same source": 0}
    today = date.today().isoformat()
    records = unapplied(records)
    for sid, tier in d["tiers"].items():
        def confirm(m: re.Match) -> str:
            cells = m.group(0).split("|")
            if tier != "no":
                cells[7] = re.sub(r"\*\*T[123]\*\*", f"**{tier.upper()}**", cells[7])
            cells[8] = f" {CONFIRMER}, {today} " if tier != "no" else " not confirmed "
            return "|".join(cells)

        survey_text, n = re.subn(rf"^\| {sid} \|.*$", confirm, survey_text, flags=re.M)
        counts["tiers"] += n if tier != "no" else 0
    confirmed = {sid for sid, tier in d["tiers"].items() if tier != "no"}

    for ours in [r for r in records if r.get("kind") == "ours" and r.get("status") == "proposed"]:
        answer = d["findings"].get(ours["saying"])
        theirs = [r for r in records if r.get("key") in ours["rests_on"]]
        if answer == "no":
            for r in [ours, *theirs]:
                r["status"] = "excluded"
        elif answer == "yes":
            # A source whose tier was refused drops out; one still undecided holds the saying back.
            if any(r["work"] not in d["tiers"] for r in theirs):
                counts["waiting for a tier"] += 1
                continue
            kept = [r for r in theirs if r["work"] in confirmed]
            for r in theirs:
                r["status"] = "ok" if r in kept else "excluded"
                if r in kept:
                    r |= {"confirmed_by": "susanne", "accessed": READ_ON}
            ours["rests_on"] = [r["key"] for r in kept] or ours["rests_on"]
            ours["status"] = "ok" if kept else "excluded"
            ours["drafted"] = READ_ON
            if kept:
                ours["reviewed_by"] = "susanne"  # the yes on the page approves our draft too
            counts["findings"] += 1 if kept else 0

    by_key = {r["key"]: r for r in records if "key" in r}
    for p in proposals:
        if d["matches"].get(match_key(p)) != "yes":
            continue
        for source in p["keys"]:
            key = f"{source}-m-{p['saying']}"
            # One verdict per work and article on a saying, however many claim rows matched it.
            shown = {(r["work"], r.get("article")) for r in records
                     if r.get("saying") == p["saying"] and r.get("status") == "ok" and r.get("kind") == "external"}
            if key in by_key:
                continue
            if (by_key[source]["work"], by_key[source].get("article")) in shown:
                counts["already shown by the same source"] += 1
                continue
            record = {k: v for k, v in by_key[source].items() if k != "match_note"}
            record |= {"key": key, "saying": p["saying"], "status": "ok", "agreement": None, "confirmed_by": "susanne"}
            records.append(record)
            by_key[key] = record
            counts["matches"] += 1
    # A saying that already has our verdict rests on every source it shows.
    for ours in [r for r in records if r.get("kind") == "ours" and r.get("status") not in iv.HELD_BACK]:
        added = [r["key"] for r in records if r.get("saying") == ours["saying"] and r.get("confirmed_by")
                 and r.get("status") == "ok" and r["key"] not in ours["rests_on"]]
        ours["rests_on"] += added
        for r in records:
            if r.get("key") in added:
                r["agreement"] = ("agrees" if r["value"] == ours["value"] else
                                  "partly" if "stammer-delvis" in (r["value"], ours["value"]) else "disagrees")
    return records, survey_text, counts


def run_apply() -> None:
    records, survey_text, counts = apply(lines(iv.DEFAULT_INPUT), lines(RESEARCH / "match-proposals.jsonl"),
                                         iv.DEFAULT_SURVEY.read_text(encoding="utf-8"), decisions())
    iv.DEFAULT_INPUT.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records), encoding="utf-8")
    iv.DEFAULT_SURVEY.write_text(survey_text, encoding="utf-8")
    print(", ".join(f"{k}: {v}" for k, v in counts.items()))
    print("Now run: uv run vaderlore-import-verdicts; uv run vaderlore-outcomes; uv run vaderlore-check")


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", nargs="?", choices=("serve", "apply"), default="serve")
    if parser.parse_args(argv).action == "apply":
        run_apply()
    else:
        serve()
    return 0


if __name__ == "__main__":
    sys.exit(main())
