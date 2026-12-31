"""Picture candidates for every named plant and saint, and the page to pick from.

    uv run --with httpx python tools/saying-pictures/candidates.py

Reads plants-saints.csv (from find_plants_saints.py) and writes candidates.json and pick.html
in research/saying-images. Pictures come from the Wikipedia article or Commons page of each
name, not from Commons search, which refuses long runs. Only freely licensed files."""
import csv, json, re, sys, collections
from pathlib import Path
import httpx
ROOT = Path(__file__).resolve().parents[2]
S = ROOT / "_bmad-output/initiative-vaderlore-och-historia/research/saying-images"
sys.path.insert(0, str(ROOT / "tools" / "event-images"))
from candidates import HEADERS, INFO, files, get, pick_page
sys.path.insert(1, str(Path(__file__).parent))
from find_plants_saints import OTHER

# plants: (Swedish label, Latin name, English)
PLANTS = {"råg":("Secale cereale","rye field"),"vinranka":("Vitis vinifera","grape harvest"),"havre":("Avena sativa","oat harvest"),
 "vete":("Triticum aestivum","wheat field"),"lin":("Linum usitatissimum","flax harvest"),"ek":("Quercus robur","oak tree"),
 "korn (sädesslaget)":("Hordeum vulgare","barley field"),"ärtor och bönor":("Pisum sativum","beans peas still life"),
 "äpple":("Malus domestica","apple tree"),"törne och slån":("Prunus spinosa","hawthorn blossom"),"kål och rovor":("Brassica oleracea","cabbage field"),
 "hassel":("Corylus avellana","hazel nuts"),"rönn":("Sorbus aucuparia","rowan tree"),"klöver":("Trifolium pratense","clover meadow"),
 "björk":("Betula pendula","birch trees"),"körsbär":("Prunus avium","cherry tree"),"potatis":("Solanum tuberosum","potato harvest"),
 "bok":("Fagus sylvatica","beech forest"),"lök":("Allium cepa","onions still life"),"humle":("Humulus lupulus","hop harvest"),
 "ros":("Rosa canina","roses"),"ask":("Fraxinus excelsior","ash tree"),"gran":("Picea abies","spruce forest"),"päron":("Pyrus communis","pear tree"),
 "maskros":("Taraxacum officinale","dandelions"),"sälg och vide":("Salix caprea","willow tree"),"tistel":("Cirsium","thistle"),
 "asp":("Populus tremula","aspen trees"),"plommon":("Prunus domestica","plum tree"),"lönn":("Acer platanoides","maple tree"),
 "al":("Alnus glutinosa","alder tree"),"fläder":("Sambucus nigra","elder blossom"),"ljung":("Calluna vulgaris","heather landscape"),
 "viol":("Viola odorata","violets"),"lind":("Tilia cordata","linden tree"),"en":("Juniperus communis","juniper"),
 "tall och fur":("Pinus sylvestris","pine tree"),"vitsippa och blåsippa":("Anemone nemorosa","wood anemones")}
SAINTS = {"Jungfru Maria":"Presentation of Christ in the Temple","Mårten":"Saint Martin and the beggar","Jakob":"Saint James the Greater",
 "Mikael":"Archangel Michael","Bartolomeus":"Saint Bartholomew","Mattias (Matts)":"Saint Matthias apostle","Urban":"Saint Urban pope grapes",
 "Laurentius (Lars)":"Saint Lawrence","Paulus (Pål)":"Saint Paul apostle","Göran (Georg)":"Saint George dragon","Vitus":"Saint Vitus",
 "Medardus":"Saint Medardus","Margareta":"Saint Margaret of Antioch","Gallus":"Saint Gall bear","Simon och Judas":"Saints Simon and Jude",
 "Petrus (Per)":"Saint Peter apostle","Matteus":"Saint Matthew evangelist","Johannes döparen":"Saint John the Baptist","Markus":"Saint Mark evangelist",
 "Gregorius":"Saint Gregory the Great","Pankratius, Servatius, Bonifatius":"Saint Servatius","Andreas (Anders)":"Saint Andrew apostle",
 "Katarina":"Saint Catherine of Alexandria","Vincent":"Saint Vincent of Saragossa","Agnes":"Saint Agnes","Sjusovarna":"Seven Sleepers of Ephesus",
 "Gertrud":"Saint Gertrude of Nivelles","Lucia":"Saint Lucy","Nikolaus":"Saint Nicholas","Maria Magdalena":"Mary Magdalene",
 "Egidius":"Saint Giles hind","Valborg":"Saint Walpurga","Klemens":"Saint Clement pope","Barbara":"Saint Barbara","Tiburtius":"Saint Tiburtius",
 "Lukas":"Saint Luke evangelist","Olof":"Saint Olaf","Swithin":"Saint Swithin","Filip och Jakob":"Apostles Philip and James","Erik":"Saint Eric king of Sweden",
 "Stefan (Staffan)":"Saint Stephen martyr","Dorotea":"Saint Dorothy","Knut":"Saint Canute","Tomas":"Saint Thomas apostle",
 "Benedictus (Bengt)":"Saint Benedict of Nursia","Ursula":"Saint Ursula","Franciskus":"Saint Francis of Assisi","Birgitta":"Saint Bridget of Sweden",
 "Henrik":"Saint Henry bishop of Finland"}
rows = list(csv.reader(open(S / "plants-saints.csv", encoding="utf-8-sig")))[1:]
items = []  # (label, kind, pages, searches)
by = collections.defaultdict(set)
for kind, name, text, page in rows:
    by[(kind, name)].add(page)
missing = []
for (kind, name), pages in by.items():
    if kind == "plant":
        latin, en = PLANTS[name]
        items.append((name, kind, pages, [f"{latin} Thomé", f"{en} painting", latin]))
    elif name != "Helige övrig":
        items.append((name, kind, pages, [f"{SAINTS[name]} stained glass", f"{SAINTS[name]} painting"]))
for entry in OTHER.replace("\n", "").split("|"):
    names, search = entry.split(":")
    names = names.split(",")
    rx = re.compile(r"(?:\b[Ss]:ta?|\b[Ss]t\.|\b[Ss]an[kc]ta?)\s*(?:%s)\b" % "|".join(names))
    pages = {p for k, n, t, p in rows if k == "saint" and rx.search(t)}
    if pages:
        items.append((names[0], "saint", pages, [f"{search} stained glass", f"{search} painting"]))
items.sort(key=lambda i: (i[1], -len(i[2]), i[0]))

TITLES = {"Presentation of Christ in the Temple":"Presentation of Jesus at the Temple","Saint Martin and the beggar":"Martin of Tours",
 "Saint James the Greater":"James the Great","Archangel Michael":"Michael (archangel)","Saint Bartholomew":"Bartholomew the Apostle",
 "Saint Matthias apostle":"Saint Matthias","Saint Urban pope grapes":"Pope Urban I","Saint Paul apostle":"Paul the Apostle",
 "Saint George dragon":"Saint George and the Dragon","Saint Gall bear":"Saint Gall","Saints Simon and Jude":"Jude the Apostle",
 "Saint Peter apostle":"Saint Peter","Saint Matthew evangelist":"Matthew the Apostle","Saint Mark evangelist":"Mark the Evangelist",
 "Saint Gregory the Great":"Pope Gregory I","Saint Andrew apostle":"Andrew the Apostle","Saint Giles hind":"Saint Giles",
 "Saint Clement pope":"Pope Clement I","Saint Luke evangelist":"Luke the Evangelist","Apostles Philip and James":"James, son of Alphaeus",
 "Saint Eric king of Sweden":"Eric IX of Sweden","Saint Stephen martyr":"Saint Stephen","Saint Canute":"Canute IV of Denmark",
 "Saint Thomas apostle":"Thomas the Apostle","Saint Henry bishop of Finland":"Bishop Henry","Saint Denis bishop":"Denis of Paris",
 "Saint Urban":"Pope Urban I","Prophet Elijah":"Elijah","Saint Louis king of France":"Louis IX of France","Saint Sophia martyr":"Sophia of Rome",
 "Saint David of Wales":"Saint David","Saint Isidore the Farmer":"Isidore the Laborer","Saint Kjeld":"Ketil of Viborg",
 "Saint Alexander":"Pope Alexander I","Saint Victor":"Victor of Marseilles","Saint Simeon":"Simeon (Gospel of Luke)",
 "Saint Eudokia":"Eudokia of Heliopolis","Saint Matrona":"Matrona of Moscow","Saint Tikhon":"Tikhon of Zadonsk",
 "Saint Julian the Hospitaller":"Julian the Hospitaller","Saint Domitilla":"Flavia Domitilla (saint)","Saint Elmo":"Erasmus of Formia",
 "Saint Calais":"Calais (saint)","Saint Dorothy":"Dorothea of Caesarea","Saint Eulalia":"Eulalia of Mérida",
 "Saint Vitalis":"Vitalis of Milan","Saint Clarus":"Clair of Nantes","Saint Denis":"Denis of Paris","Saint Fortunatus":"Venantius Fortunatus",
 "Saint Gangulf":"Gangulphus","Saint Hedwig":"Hedwig of Silesia","Saint Mocius":"Mocius","Saint Pharaildis":"Pharaildis","Saint Kjeld":"Kjeld","Saint Clarus":"Clarus (abbot)","Saint Aubin":"Albinus of Angers"}
GLASS = re.compile(r"(?i)glass|window|vitrail|fenster|glasmål")

def pictures(client, host, title):
    return list(files(get(client, host, INFO | {"generator": "images", "gimlimit": 50, "redirects": 1, "titles": title})))

path = S / "candidates2.json"
done = {r["slug"]: r for r in json.loads(path.read_text(encoding="utf-8"))} if path.exists() else {}
out = []
with httpx.Client(headers=HEADERS, timeout=60) as client:
    for name, kind, pages, searches in items:
        slug = f"{kind}:{name}"
        row = done.get(slug)
        if not row or not row["candidates"]:
            if kind == "plant":
                latin, en = PLANTS[name]
                found = pictures(client, "commons.wikimedia.org", latin) + pictures(client, "en.wikipedia.org", latin)
                found.sort(key=lambda c: (not re.search(r"(?i)illustration|thom|köhler|sturm|flora", c["title"]), not c["painted"]))
            else:
                base = searches[1].removesuffix(" painting")
                found = pictures(client, "en.wikipedia.org", TITLES.get(base, base))
                if len(found) < 3:
                    found += pictures(client, "de.wikipedia.org", TITLES.get(base, base))
                    found += pictures(client, "commons.wikimedia.org", TITLES.get(base, base))
                found.sort(key=lambda c: (not GLASS.search(c["title"]), not c["painted"]))
            unique = list({c["title"]: c for c in found}.values())[:30]
            row = {"slug": slug, "sv": ("Växt: " if kind == "plant" else "Helgon: ") + name,
                   "date": f"{len(pages)} ordspråk", "candidates": unique}
            done[slug] = row
            path.write_text(json.dumps(list(done.values()), ensure_ascii=False, indent=1), encoding="utf-8")
            print(slug, len(unique), flush=True)
        out.append(row)
import unicodedata, copy
def fold(t):
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c))
seen = collections.Counter(c["title"] for r in out for c in r["candidates"])
ids = {}
for name, kind, pages, searches in items:
    if kind == "saint":
        base = searches[1].removesuffix(" painting")
        words = re.findall(r"[a-z]{4,}", fold(TITLES.get(base, base) + " " + name))
        ids[f"saint:{name}"] = {w[:5] for w in words if w not in ("saint", "saints", "apostle", "evangelist", "great", "pope")}
final = []
for r in out:
    keep = [c for c in r["candidates"] if seen[c["title"]] <= 3]
    if r["slug"] in ids:
        keep.sort(key=lambda c: not any(w in fold(c["title"]) for w in ids[r["slug"]]))
    elif r["slug"].startswith("plant:"):
        genus = fold(PLANTS[r["slug"].split(":", 1)[1]][0].split()[0])[:5]
        # the plant itself first, botanical plates before other pictures; pests and maps last
        keep.sort(key=lambda c: (genus not in fold(c["title"]), not re.search(r"(?i)illustration|sturm|köhler|flora", c["title"])))
    final.append(r | {"candidates": keep[:8]})
(S / "candidates.json").write_text(json.dumps(final, ensure_ascii=False, indent=1), encoding="utf-8")
(S / "pick.html").write_text(pick_page(final).replace("Välj en bild per händelse", "Välj en bild per växt och helgon"), encoding="utf-8")
print(len(final), "names; without:", [r["slug"] for r in final if not r["candidates"]])
