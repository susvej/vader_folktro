"""Story 3.10, January 2027: Claude's modern wording, old words and explanations for the 31
scheduled sayings, by number in january-input.jsonl. Not checked by a person.

    uv run python tools/modern-swedish/january.py    write january.jsonl and january-review.md

Row = (number, modern or "", old words [(old, modern, "a" archaic | "d" dialect)], explanation or "",
True where the explanation holds our own interpretation, doubt for the owner or "")."""
import json

from pilot import OUT, read, write

R = [
(0, "Regnar det nyårsdagen och den 2 januari, så blir sädesskörden svår.", [("sädesbergningen", "sädesskörden", "a")], "", False, ""),
(1, "", [], "Macarius är ett helgon med dag den 2 januari. Vädret den dagen ansågs visa hur vädret blir i september.", False, ""),
(2, "Stormar det på den tionde natten, då ska mycket skog förstöras, och nästan alla fruktträd ta skada det året.", [("förgås", "förstöras", "a")], "Det handlar troligen om de tolv nätterna efter jul, då vädret ansågs spå om det kommande året. Den tionde natten infaller kring den 3 januari.", True, ""),
(3, "4 januari. Den här dagen visar hur november blir.", [], "En gammal regel säger att var och en av de tolv dagarna efter jul visar vädret i en av årets månader.", True, ""),
(4, "", [], "Höstacken är djurens vinterfoder. Hördes hackspetten redan i januari väntade man en lång vinter, så att fodret måste räcka länge. Venetien är området i norra Italien runt Venedig.", True, ""),
(5, "", [], "", False, ""),
(6, "Den kalla januari får koltrasthonan att frysa på äggen.", [], "Koltrasten lägger vanligen ägg först på våren. Talesättet säger att januari är så kall att en fågel som ruvar då skulle frysa.", True, ""),
(7, "8 januari. Den här dagen visade förmiddagen hur juni blir och eftermiddagen hur maj blir.", [("förkunnade", "visade", "a")], "En gammal regel säger att dagarna efter jul visar vädret i årets månader. Den här dagen delas mellan två månader.", True, ""),
(8, "När sydvinden ryter i januari fylls kyrkogårdarna snabbt.", [("sunnanvinden", "sydvinden", "a")], "Milt och stormigt väder mitt i vintern ansågs föra med sig sjukdom, så att många dog.", True, ""),
(9, "", [], "", False, ""),
(10, "Sådant väder det var under nyårsnymånen, skulle det bli tre nymånar i rad.", [("nyårsnyet", "nyårsnymånen", "a"), ("ny", "nymånar", "a")], "Årets första nymåne ansågs visa vädret: det skulle komma igen vid de tre nymånar som följde.", True, ""),
(11, "Om aftonstjärnan går före nymånen, betyder det god skörd, men går nymånen före och stjärnan efter, blir det dyrtid.", [("nyet", "nymånen", "a"), ("betecknar", "betyder", "a"), ("årsväxt", "skörd", "a"), ("dyr tid", "dyrtid", "a")], "Aftonstjärnan är planeten Venus på kvällshimlen. Det gäller vilken som går först, den eller nymånen. Dyrtid är när maten är knapp och dyr.", False, ""),
(12, "", [], "Knut, tjugondag jul, är den 13 januari. Kyndelsmäss är den 2 februari.", False, ""),
(13, "Är Felix våt, sitter bonden och gråter.", [("akermannen", "bonden", "a")], "Felix har sin dag den 14 januari. Regn eller tö den dagen ansågs varsla om ett dåligt år för bonden.", True, ""),
(14, "Dansar myggorna kring Habakuk, får bonden se efter fodret.", [], "Habakuks dag är här den 15 januari. Mygg så tidigt betyder mild vinter, och då väntade man en sen vår då djurens foder kunde ta slut.", True, ""),
(15, "", [], "", False, ""),
(16, "", [], "", False, ""),
(17, "Om vattnet fryser till is på Petri stol, försvinner isen inte förrän efter fyrtio dagar.", [], "Petri stol är en kyrklig festdag till aposteln Petrus ära, här den 18 januari.", False, ""),
(18, "Vid Hindersmässan är det vackraste vintervädret alla år.", [("Hindriksmässo", "Hindersmässan", "a")], "Hindersmässan är den 19 januari, till minne av helgonet Henrik.", False, ""),
(19, "Vid Sebastian börjar saven stiga i träden.", [], "Sebastian har sin dag den 20 januari. Att saven stiger är ett av de första tecknen på vår.", False, ""),
(20, "Skiner solen på Agnes dag, blir frukten maskäten; är det mulet, blir frukten frisk. (slov.)", [("maskstungen", "maskäten", "a")], "Agnes har sin dag den 21 januari.", False, ""),
(21, "På S:t Vincentius stor köld, på S:t Lars stor hetta; den ena som den andra varar kort.", [("föga", "kort", "a")], "Vincentius dag är den 22 januari och Lars dag den 10 augusti. Stark köld i januari och stark värme i augusti går båda snart över.", False, ""),
(22, "", [], "Ett gods är en stor lantgård. Att kunna köpa ett gods betyder att bli mycket rik.", False, ""),
(23, "När det åskar i januari, åskar det årets alla månader. – Vendée.", [], "Vendée är ett område i västra Frankrike. Där är talesättet upptecknat.", False, ""),
(24, "", [], "Bron är isen på sjöar och floder. Den lägger sig vid Antonius dag, den 17 januari, och bryter upp vid Paulus dag, den 25 januari.", True, ""),
(25, "", [], "Polykarpus har sin dag den 26 januari.", False, ""),
(26, "", [], "S:t Paulus dag, Pålsmäss, är den 25 januari.", False, ""),
(27, "", [], "Karldagen är den 28 januari, då Karl har namnsdag.", False, ""),
(28, "", [], "", False, ""),
(29, "", [], "Kyndelsmäss är den 2 februari. Antalet dimmiga dagar före den ansågs visa hur många dagar med snöyra som kommer efter.", False, ""),
(30, "Är Brigidas dag vit blir varje dike fullt.", [], "Brigidas dag är den 1 februari. En vit dag är en dag med snö. Talesättet menar troligen att mycket vatten väntar.", True, ""),
]
KIND = {"a": "ett äldre ord", "d": "ett dialektord"}


CORRECTIONS = OUT / "january-corrections.json"  # downloaded from january-review.html


def main():
    inp = read(OUT / "january-input.jsonl")
    fixes = json.loads(CORRECTIONS.read_text(encoding="utf-8")) if CORRECTIONS.exists() else {}
    assert [r[0] for r in R] == list(range(len(inp)))
    rows, md = [], ["# January 2027: the 31 scheduled sayings", "",
                    "Written by Claude, not checked by a person. \"Tolkning\" = the explanation holds our own reading.", ""]
    for (n, modern, words, explanation, interpretation, doubt), s in zip(R, inp):
        assert len(explanation.split()) <= 40, n
        if modern == s["text"]:
            modern = ""
        lines = [f"”{old}” är {KIND[kind]} för ”{new}”." for old, new, kind in words]
        row = {"id": s["id"], "on": s["on"], "modern": modern, "wordNotes": lines,
               "explanation": explanation, "interpretation": interpretation, "by": "claude", "doubt": doubt}
        fix = fixes.get(s["id"], {})
        row |= {k: fix[k] for k in ("modern", "wordNotes", "explanation") if k in fix}
        row["checked"] = bool(fix.get("ok"))
        modern, lines, explanation = row["modern"], row["wordNotes"], row["explanation"]
        rows.append(row)
        md += [f"### {s['on'][8:].lstrip('0')} januari", s["text"], ""]
        md += [f"- **Modern:** {modern}"] if modern else []
        md += [f"- **Ord:** {' '.join(lines)}"] if lines else []
        md += [f"- **Förklaring{' (tolkning)' if interpretation else ''}:** {explanation}"] if explanation else []
        md += [f"- **Doubt:** {doubt}"] if doubt else []
        md += [""] if modern or lines or explanation else ["Nothing to add.", ""]
    write(OUT / "january.jsonl", rows)
    (OUT / "january-review.md").write_text("\n".join(md), encoding="utf-8", newline="\n")
    print(len(rows), "sayings;", sum(bool(r["modern"]) for r in rows), "modern,",
          sum(bool(r["wordNotes"]) for r in rows), "with word lines,",
          sum(bool(r["explanation"]) for r in rows), "explained,",
          sum(r["interpretation"] for r in rows), "interpretations")


if __name__ == "__main__":
    main()
