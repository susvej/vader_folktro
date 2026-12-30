"""Build the story 6.4 review page and event files from sheet.jsonl.

A row with ``approved`` (the date) is imported; the others are on the review page. A claim
with ``public`` (a Swedish sentence) is a weather claim and is shown on the event's page.

Usage: uv run python tools/verify-events/build_events.py review OUT.html [CHECK.json]
       uv run python tools/verify-events/build_events.py import [GRAPH_DIR]
``import`` writes graph/events/*.ttl and the new
graph/sources/*.ttl, and leaves existing files alone.
"""

import html
import json
import sys
from pathlib import Path

from vaderlore.site import event_date

from check_sheet import ROOT, rows

PREFIXES = """@prefix :               <https://example.org/vaderlore/> .
@prefix event:          <https://example.org/vaderlore/event/> .
@prefix climatecontext: <https://example.org/vaderlore/climate-context/> .
@prefix climateperiod:  <https://example.org/vaderlore/climate-period/> .
@prefix source:         <https://example.org/vaderlore/source/> .
@prefix agent:          <https://example.org/vaderlore/agent/> .
@prefix claim:          <https://example.org/vaderlore/weather-claim/> .
@prefix precision:      <https://example.org/vaderlore/precision/> .
@prefix evidence:       <https://example.org/vaderlore/evidence-type/> .
@prefix calendar:       <https://example.org/vaderlore/calendar/> .
@prefix dct:            <http://purl.org/dc/terms/> .
@prefix prov:           <http://www.w3.org/ns/prov#> .
@prefix rdfs:           <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:            <http://www.w3.org/2001/XMLSchema#> .
@prefix lang:           <http://id.loc.gov/vocabulary/iso639-1/> .
@prefix edtf:           <http://id.loc.gov/datatypes/edtf/> .
"""


def s(value, tag=""):
    return json.dumps(value, ensure_ascii=False) + (f"@{tag}" if tag else "")


def event_ttl(row):
    lines = [
        f"    a :WeatherRelatedEvent ;",
        f"    rdfs:label {s(row['label_sv'], 'sv')} , {s(row['label_en'], 'en')} ;",
        f"    :hasText {s(row['text'], 'sv')} ;",
        f"    :hasDate {s(row['date'])}^^edtf:EDTF ;",
        f"    :hasDatePrecision precision:{row['precision']} ;",
    ]
    if row["calendar"]:
        lines.append(f"    :hasCalendar calendar:{row['calendar']} ;")
    if row["source_date"]:
        lines.append(f"    :sourceDate {s(row['source_date'], 'sv')} ;")
    lines += [
        "    :hasEvidenceType " + " , ".join(f"evidence:{x}" for x in row["evidence"]) + " ;",
        "    :hasTopic " + " , ".join(s(x, "en") for x in row["topics"]) + " ;",
        "    dct:source " + " ,\n        ".join(f"source:{x['id']}" for x in row["sources"]),
    ]
    langs = {x["id"]: x["lang"] for x in row["sources"]}
    claims = [(f"claim:{row['slug']}-{i}", c) for i, c in enumerate((c for c in row["claims"] if "public" in c), 1)]
    if claims:
        lines[-1] += " ;"
        lines.append("    :hasWeatherClaim " + " , ".join(name for name, _ in claims))
    context = row.get("climate")
    if context:
        name = f"climatecontext:{row['slug']}-{context['period']}"
        lines[-1] += " ;"
        lines.append(f"    :hasClimateContext {name}")
    lines[-1] += " ."
    if context:
        lines.append(f"\n{name}\n    a :ClimateContext ;\n    :climatePeriod climateperiod:{context['period']} ;\n"
                     f"    :citedSource source:{context['source']} ;\n    :uncertainty {s(context['uncertainty'], 'sv')} .")
    for name, c in claims:
        lines.append(f"\n{name}\n    a :WeatherClaim ;\n    :hasText {s(c['public'], 'sv')} ;\n"
                     f"    :quotation {s(c['quote'], langs[c['source']])} ;\n    dct:source source:{c['source']} .")
    return (f"# Event: {row['label_en']} (story 6.4). Claims and quotes: row {row['number']} of\n"
            "# research/history-candidates/sheet.jsonl.\n\n"
            f"{PREFIXES}\nevent:{row['slug']}\n" + "\n".join(lines) + "\n")


def source_ttl(src, approved):
    return (f"# Source: {src['label']} (story 6.4).\n#\n# Tier: {src['tier']}, {src['reason']}.\n"
            f"# Confirmed by the owner, {approved}.\n\n{PREFIXES}\n"
            f"source:{src['id']}\n    a :Source ;\n"
            f"    rdfs:label {s(src['label'], 'sv')} ;\n"
            f"    :hasTitle {s(src['title'], src['lang'])} ;\n"
            f"    :hasEdition {s(src['edition'], 'en')} ;\n"
            f"    dct:language lang:{src['lang']} ;\n"
            f"    prov:wasAttributedTo agent:{src['agent']} ;\n"
            f"    dct:source <{src['url']}> ;\n"
            '    :accessedOn "2026-12-29"^^xsd:date ;\n'
            f"    dct:license <{src['license']}> .\n\n"
            f"agent:{src['agent']}\n    a prov:Agent ;\n"
            f"    rdfs:label {s(src['author'], 'en')} .\n")


def write_graph(graph_dir):
    for row in (r for r in rows() if r.get("approved")):
        (graph_dir / "events" / f"{row['slug']}.ttl").write_text(event_ttl(row), encoding="utf-8", newline="\n")
        for src in row["sources"]:
            path = graph_dir / "sources" / f"{src['id']}.ttl"
            if not path.exists():
                path.write_text(source_ttl(src, row["approved"]), encoding="utf-8", newline="\n")


def review(out, check):
    e = html.escape
    flags = {r["number"]: r for r in check}
    waiting = [r for r in rows() if not r.get("approved")]
    parts = ['<!DOCTYPE html>\n<html lang="sv"><head><meta charset="utf-8"><title>Händelser att godkänna</title>',
             "<style>body{font:16px/1.5 system-ui;max-width:52rem;margin:2rem auto;padding:0 1rem}"
             "table{border-collapse:collapse;width:100%;font-size:.85rem}td,th{border:1px solid #ccc;"
             "padding:.4rem;text-align:left;vertical-align:top}.text{font-size:1.1rem}</style></head><body>",
             f"<h1>Händelser att godkänna ({len(waiting)})</h1>"]
    for row in waiting:
        sources = {x["id"]: x for x in row["sources"]}
        parts.append(f"<h2>{row['number']}. {e(row['label_sv'])}</h2>"
                     f"<p><b>{e(event_date(row['date'], row['precision']))}</b> · {e(', '.join(row['evidence']))} · "
                     f"{e(', '.join(row['topics']))}</p><p class=text>{e(row['text'])}</p>"
                     "<table><tr><th>Påstående</th><th>Citat ur källan</th><th>Källa och nivå</th></tr>")
        for c in row["claims"]:
            x = sources[c["source"]]
            parts.append(f"<tr><td>{e(c['claim'])}{' <b>(på sajten: ' + e(c['public']) + ')</b>' if 'public' in c else ''}</td><td lang={x['lang']}>{e(c['quote'])}</td>"
                         f"<td><a href=\"{e(x['url'])}\">{e(x['label'])}</a><br>{x['tier']}: {e(x['reason'])}</td></tr>")
        parts.append("</table>")
        found = flags.get(row["number"], {})
        notes = [f"Påstående {f['number']} ({f['supports']}): {f['note']}" for f in found.get("flags", [])]
        notes += [f"Inte täckt av citat: {x}" for x in found.get("uncovered", [])]
        notes += [f"Citat saknas i källan: påstående {i}" for i in found.get("quote_missing", [])]
        if notes:
            parts.append("<details><summary>Kontrollens anmärkningar (" + str(len(notes)) + ")</summary><ul>"
                         + "".join(f"<li>{e(n)}</li>" for n in notes) + "</ul></details>")
    out.write_text("\n".join(parts) + "</body></html>\n", encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1] == "review":
        check = json.loads(Path(sys.argv[3]).read_text(encoding="utf-8")) if len(sys.argv) > 3 else []
        review(Path(sys.argv[2]), check)
    elif sys.argv[1] == "import":
        write_graph(Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "graph")
    else:
        sys.exit(__doc__)
