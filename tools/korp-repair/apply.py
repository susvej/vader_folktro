"""Turn the checked proposals into the importer's digests (2026-12-30, the first 550 sayings).

    uv run python tools/korp-repair/apply.py

Two batches: the 550 sayings answered first (changed.json, partial.jsonl) and the other 414
(changed2.json, full-gemini.jsonl). Writes corrections-korp.jsonl, comments-korp.jsonl and
removed-korp.jsonl in content-volume/digests/. Both batches' removals are the owner's
decision of 2026-12-30; removals-proposed.md lists the second batch. The lists
below are what Claude's check of the proposals changed.
"""
import json

from sample import OUT

DIGESTS = OUT.parent / "content-volume" / "digests"
BY = {"by": "claude", "date": "2026-12-30"}

# Numbers are positions in changed.json.
SKIP = {24, 157}  # the proposal dropped words and repaired nothing that matters
OVERRIDE = {
    16: "Föra[?] Mikaels dag kommer alltid snön.",
    27: "Är ekollonen många och tidigt komne[?], kommer det mycket snö före jul, der efter mycket kallt[?], är det maskar i dom blir det ett gott år, äro de inuti våta blir det en rengnig sommar, äro de magra, blir sommaren torr och het.",
    50: "Den 1:sta Egidius[?]. Sådan väderleken är denna dag, sådan förbliver den över huvud taget under loppet av hela månaden.",
    103: "Hände det tre veckor före jul så blev det regn tre veckor före midsommar.",
    139: "Med genväder menas att ifall det t.ex. kommer rikligt med nederbörd under den första veckan månad, så blir det samma väderlek d.v.s. regn under i den[?] januari första veckan i juli månad och så undan för undan, men var det solsken och uppehållsväder, så blev det samma väderlek sex månader senare.",
    160: "när grisarna buro halmstrån i mun betydde det oväder strax. En försenad vårdag, ansågs som fjorton dagar försenad skörd.",
}
DAYS = {  # saying ID prefix: the comment naming the day the wording only points to
    "blev-det-sno-da-hade-man": "Dagen det gäller är trettondagen.",
    "blir-det-frost-da-sa-skulle": "Dagen det gäller är den 9 mars.",
    "da-skulle-det-vara-vackert": "Dagen det gäller är den 1 augusti.",
    "da-var-det-vanligen-kallt": "Dagen det gäller är den 14 mars.",
    "darmed-menade-man-att-om": "Det gäller Annandagsmässonatten, som källan kallar Annersmässenatt.",
    "den-dagens-vaderlek-forutsager": "Dagen det gäller är Gallusdagen.",
    "det-brukade-vara-en-vacker": "Dagen det gäller är Annadagen.",
    "dom-trodde-att-sadan-vaderleke": "Dagen det gäller är Egidiusdagen, den 1 september.",
    "fick-man-ett-gott-regn": "Dagen det gäller är Urbanusdagen.",
    "fros-inte-saden-da": "Dagarna det gäller är den 28, 29 och 30 april.",
    "hurudant-vadrat-ty-om": "Dagen det gäller är Sjusovaredagen.",
    "men-om-det-regnade-under": "Nätterna det gäller är den 15, 22 och 24 februari.",
    "men-regnade-det-denna-dag": "Dagen det gäller är Egidiusdagen.",
    "och-kommer-sno-denna-dag": "Dagen det gäller är kyndelsmässodagen, den 2 februari.",
}

# Removals: positions among the "not" answers where Claude would keep the saying, or is unsure.
KEEP = {8, 36, 38, 40, 41, 45, 47, 48, 95, 129, 130, 139}
UNSURE = {12, 23, 24, 35, 37, 57, 65, 106, 131, 137}


# The second batch: positions in changed2.json, and among its "not" answers.
OVERRIDE2 = {
    0: "Nikolausdagens väder brukade utvisa hela månadens väderlek; påstod dom gamle, men det stämmer nog inte alltid.",
    67: "Regnar det pingstdagen blir det mältasäd.",
    96: "t.ex. om månen vid nytändning eller första kvarteret stod upprätt betydde det vackert väder och ingen nederbörd men låg den på rygg liksom en skopa, var det nederbörd att vänta.",
    119: "Om[?] \"varenätterna\" \"fröso ihop\" d.v.s. om[?] det var frost natten till den 25 mars, och frost natten till 6 april (gamla varfenatten), så blev det frost i 40 nätter.",
}
KEEP2 = {3, 5, 23, 28, 32, 38, 41, 42, 44, 46, 56, 59, 69}
UNSURE2 = {1, 9, 12, 18, 21, 22, 24, 33, 45, 49, 60, 61, 63, 65, 66}
# Sayings with a published verdict, kept by the owner 2026-12-30.
SAVED = ("efter-regn-later-gud-solen-skina", "farmor-hade-kant-i-sina-ben")
DAY, DAYS_ = "Dagen det gäller är ", "Dagarna det gäller är "
DAYS2 = {
    "om-de-natterna-voro-lugna-och-5b29": "Nätterna det gäller är gamsommarnätterna.",
    "om-de-regna-da-vart-de": DAY + "Kristi himmelsfärdsdag.",
    "om-det-denna-dag-blaste-ostlig": DAY + "Mikaelidagen, den 29 september.",
    "om-det-fryser-da-sa-ar-f220cd": "Natten det gäller är gamla vaffernatten.",
    "om-det-har-drypt-av-taken-94af17": DAY + "Mattiasdagen.",
    "om-det-regnade-den-dagen-sa-02da36": DAY + "Marta, den 26 juli.",
    "om-det-var-dimmigt-da-sa-513a60": DAY + "Mårten.",
    "om-det-var-fint-vader-skulle": DAY + "Gregorius.",
    "om-det-var-solsken-da-sa-7e15f8": DAY + "Larsmässodagen.",
    "om-det-var-solsken-och-stark-30045": DAY + "Bartolomeidagen.",
    "om-det-var-torrtaen-dagen": DAY + "Gallusdagen.",
    "om-det-var-vackert-vader-da-ea6287": DAY + "den 13 mars.",
    "om-man-blaste-pa-insidan-av": DAY + "Allhelgonadagen.",
    "omadet-blaser-fran-nol": DAY + "de 40 martyrernas dag, den 9 mars.",
    "regn-pa-den-dagen-lovade-god": DAY + "Margareta.",
    "regnade-det-den-natten-skulle-somm": "Natten det gäller är vårfrudagsnatten.",
    "regnar-det-da-sa-kommer-det-02db48": DAY + "sjusovardagen.",
    "sa-langt-regnet-gar-ned-i": DAY + "långfredagen.",
    "sadan-som-vaderleken-var-denna-dag": DAY + "Gallus, den 16 oktober.",
    "sadan-vaderleken-ar-denna-dag-sada": DAY + "Egidius, den 1 september.",
    "sadan-vaderleken-var-den-dagen-ble": DAY + "kyndelsmässodagen.",
    "sadant-vader-som-det-var-da-57c473": DAY + "Petrusdagen.",
    "sadant-vader-som-det-var-pa-066588": DAY + "Allhelgonadagen.",
    "sadant-vadret-ar-i-dag": DAY + "Egidius.",
    "sadant-vadret-var-den-dagen-sadant": DAY + "Petri fängelses dag, den 1 augusti.",
    "saningsdagar9-forl": DAYS_ + "Ture och Tyko.",
    "sno-som-faller-denna-dag": DAY + "Andersdagen, den 30 november.",
    "ty-om-det-regnade-den-dagen": DAY + "Eskilsmässodagen, den 12 juni.",
    "under-dessa-dagar-vantade-man-regn": DAYS_ + "fruntimmersveckan, den 19–24 juli.",
    "vadret-pa-dessa-namnsdagar": DAYS_ + "Urbanus, Vilhelmina och Beda.",
    "var-dagen-klar-blef-det": DAY + "Bartolomeus.",
    "var-den-klar-pa-morgonen": DAY + "Benediktus, den 22 mars.",
    "var-det-kallt-den-dagen-sa-e22c63": DAY + "de 40 martyrernas dag, den 9 mars.",
    "var-det-sno-pa-taken-da": DAY + "våffeldagen, den 25 mars.",
    "var-det-vackert-vader-da-sa-b4d966": DAY + "Ansgariusdagen, den 4 februari.",
    "var-frost-den-natten-skulle-40": "Natten det gäller är vårfrudagsnatten.",
    "var-vadret-vackert-och-klart-da": DAY + "Josefsdagen, den 19 mars.",
    "yrkar-vidare-om-solen-gick-ned": DAY + "Petri fäng.",
}


def read_rows(name):
    return [json.loads(x) for x in (OUT / name).read_text(encoding="utf-8").splitlines()]


def unique_ids():
    """{saying: unique_id}, from the input rows, so that removed sayings are still known."""
    with (OUT.parent / "content-volume" / "sayings.jsonl").open(encoding="utf-8") as f:
        by_row = {r["id"]: r["unique_id"] for r in map(json.loads, f)}
    return {r["saying"]: by_row[r["row"]] for r in read_rows("context.jsonl")}


def write(path, rows):
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8", newline="\n")


def corrections(name, skip, override):
    changed = json.loads((OUT / name).read_text(encoding="utf-8"))
    return [(r, override.get(i, r["corrected"].strip())) for i, r in enumerate(changed) if i not in skip]


def main():
    ids = unique_ids()
    pairs = corrections("changed.json", SKIP, OVERRIDE) + corrections("changed2.json", set(), OVERRIDE2)
    fixed = [{"unique_id": ids[r["saying"]], "was": r["text"], "text": text} | BY for r, text in pairs if text != r["text"]]
    write(DIGESTS / "corrections-korp.jsonl", fixed)

    first = read_rows("partial.jsonl")
    done = {r["saying"] for r in first}
    second = [r for r in read_rows("full-gemini.jsonl") if r["saying"] not in done]
    comments = []
    for rows, days in ((first, DAYS), (second, DAYS2)):
        for prefix, comment in days.items():
            saying, = [r["saying"] for r in rows if r["saying"].startswith(prefix)]
            comments.append({"unique_id": ids[saying], "comment": comment} | BY)
    write(DIGESTS / "comments-korp.jsonl", comments)

    no = [r for r in first if r["label"] == "not"]
    proposed = [r for r in second if r["label"] == "not"]
    gone = [r["saying"] for n, r in enumerate(no) if n not in KEEP | UNSURE and not r["saying"].startswith(SAVED)]
    gone += [r["saying"] for n, r in enumerate(proposed) if n not in KEEP2 | UNSURE2]
    write(DIGESTS / "removed-korp.jsonl",
          [{"unique_id": ids[s], "reason": "not a weather saying: farming advice, an explanation or a personal remark",
            "by": "owner", "date": "2026-12-30"} for s in gone])

    wording = json.loads((OUT / "wording.json").read_text(encoding="utf-8"))
    groups = {
        "Borttagna": [n for n in range(len(proposed)) if n not in KEEP2 | UNSURE2],
        "Osäkra": sorted(UNSURE2),
        "Claude vill behålla (Gemini föreslog borttagning)": sorted(KEEP2),
    }
    out = (f"# Borttagning, andra omgången ({len(proposed)} av {len(second)} Korp-ordspråk)\n\n"
           "De första togs bort efter ägarens beslut 2026-12-30; resten är kvar.\n")
    for title, numbers in groups.items():
        out += f"\n## {title}: {len(numbers)}\n\n" + "".join(f"- {n}. {wording[proposed[n]['saying']]}\n" for n in numbers)
    out += "\n## Oläsliga, lämnade orörda\n\n" + "".join(
        f"- {wording[r['saying']]}\n" for r in first + second if r["label"] == "unreadable")
    (OUT / "removals-proposed.md").write_text(out, encoding="utf-8", newline="\n")
    print(f"{len(fixed)} corrections, {len(comments)} day comments, {len(gone)} removed")


if __name__ == "__main__":
    main()
