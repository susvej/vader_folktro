"""Old Swedish day names by modern date (FR-CNT-07), and the names of movable feasts.

``DAY_NAMES`` holds, for every fixed month and day that occurs in the rows of spike 6 and
story 3.4 (243 dates: 131 from the Swedish rows, 112 more that only rows in other
languages bring, added by story 3.2 and marked so in the comments), the name in force just before the name-day reform of
1901: its märkesdag where it has one, otherwise the saint or name(s) the almanac gave the
day in 1900.

Source, checked 2026-12-25 (also for the 9 dates story 3.4 added: 16 februari, 1 and 17
mars, 6 april, 19 maj, 6 juni, 18 juli, 25 augusti, 30 september, and the 112 dates of
story 3.2, fetched through the MediaWiki API into
research/content-volume/imports/sv-wikipedia-dates/; some of those articles title the
section "Dagens namn"): Swedish Wikipedia's article for each date
(https://sv.wikipedia.org/wiki/<dag>_<månad>, e.g. https://sv.wikipedia.org/wiki/27_juli),
section "Namnsdagar – I den svenska almanackan", list "Föregående i kronologisk ordning",
the entry for the period that includes 1900. That entry can join names that followed
each other on the date before 1901; only the name(s) still there just before 1901 are
kept: a name the article says was replaced, shortened or removed before 1901 is dropped,
and names it says stood together on the date ("tillsammans med", e.g. Carolus Magnus och
Karl) are both kept. A name the article says only occurred on the date at times (e.g. "på
1790-talet, men utgick sedan") is dropped too. Those sections cite Eva Brylla (red.),
*Namnlängdsboken* (Norstedts ordbok, 2000) and Bengt af Klintberg, *Namnen i almanackan*
(Norstedts ordbok, 2001). Spelling variants ("A eller B") are reduced to the first form
and parenthesised remarks dropped. Where the same article names the day's märkesdag
(under "Återkommande bemärkelsedagar" or in the almanac section), that name is used
instead and the almanac entry is kept in the comment. Two names follow the approved plan
of story 3.1 instead (its matrix and acceptance criteria): 2 februari "Kyndelsmäss" (the
article: Kyndelsmässodagen) and 27 juli "Sjusovaredagen" (the article gives
"Sjusovardagen", from the Finland-Swedish almanac).

The table always wins. A fixed date with no entry is an error (``day_name`` raises), so
the importer fails loudly instead of inventing a name; add the date to the table, from
the same source, when new rows bring one.

``MOVABLE_FEASTS`` maps the spellings of movable feasts and of the weekdays (Måndag …
Söndag, any spelling or case, also the definite form such as "Fredagen") in the rows to
one Swedish name each, also the German, English, French, Italian, Dutch, Danish,
Norwegian and Polish spellings (Ostern, Easter, Pâques, Pfingsten, Whitsunday, Karfreitag,
Freitag …; story 3.2) (``movable_feast``). A feast it does not know, or a string naming several
(joined by ";", "/", "," or " och "), is returned as ``None``: the importer gives such a
saying no day name and lists it in its report.
"""

from __future__ import annotations

import re

MONTHS = ["januari", "februari", "mars", "april", "maj", "juni", "juli", "augusti",
          "september", "oktober", "november", "december"]

DAY_NAMES: dict[tuple[int, int], str] = {
    (1, 1): 'Nyårsdagen',
    (1, 2): 'Abel och Set',
    (1, 3): 'Enok',
    (1, 4): 'Titus',
    (1, 5): 'Simeon',
    (1, 6): 'Trettondedag jul',
    (1, 7): 'August',  # story 3.2
    (1, 8): 'Erhard',  # story 3.2
    (1, 9): 'Julianus',  # story 3.2
    (1, 10): 'Nikanor',  # story 3.2
    (1, 11): 'Hyginus',  # story 3.2
    (1, 12): 'Arkadius',  # story 3.2
    (1, 13): 'Tjugondedag jul',  # märkesdag; almanac before 1901: Knut och Tjugondedag jul
    (1, 14): 'Felix',
    (1, 15): 'Maurus',  # story 3.2
    (1, 17): 'Antonius',  # story 3.2
    (1, 18): 'Prisca',  # story 3.2
    (1, 19): 'Hindersmässa',  # märkesdag; almanac before 1901: Henrik och Hindersmässa
    (1, 20): 'Fabianus och Sebastian',  # story 3.2
    (1, 21): 'Agnes, Agneta och Agnetis',  # story 3.2
    (1, 22): 'Vincentius',
    (1, 25): 'Pålsmäss',  # märkesdag; almanac before 1901: Paulus, Pauli omvändelse och Pålsmäss
    (1, 26): 'Polykarpus',
    (1, 27): 'Krysostomus',  # story 3.2
    (1, 28): 'Carolus Magnus och Karl',
    (2, 1): 'Maximiliana',  # story 3.2
    (2, 2): 'Kyndelsmäss',  # märkesdag (Kyndelsmässodagen), name as in the story 3.1 plan; almanac before 1901: Marie kyrkogångsdag
    (2, 3): 'Blåsmässa',  # märkesdag; almanac before 1901: Blasius
    (2, 4): 'Ansgarius',
    (2, 5): 'Agata',  # story 3.2
    (2, 6): 'Dorotea',
    (2, 8): 'Malakias',  # story 3.2
    (2, 10): 'Eugenia',  # story 3.2
    (2, 11): 'Eufrosyne',  # story 3.2
    (2, 12): 'Eulalia',  # Ebba (1790s) went earlier (story 3.2)
    (2, 14): 'Valentin',  # also Valentinus (story 3.2)
    (2, 15): 'Sigfrid',
    (2, 16): 'Juliana',  # replaced by Julia in 1901
    (2, 21): 'Hilarius',  # also Hilarius biskop; Holger (1790s) went earlier (story 3.2)
    (2, 22): 'Peter Katt',  # märkesdag; almanac before 1901: Petrus Cathedraticus
    (2, 24): 'Mattias',  # almanac before 1901: Mattias och (vart fjärde år) Skottdagen
    (2, 25): 'Victorianus',  # also Victorinus (story 3.2)
    (2, 26): 'Nestor',  # story 3.2
    (2, 28): 'Maria',  # story 3.2
    (2, 29): 'Maria',  # leap day: until 1996 the leap day was 24 februari and 28 februari's names fell on the 29th (story 3.2)
    (3, 1): 'Albin',  # replaced Albinus in 1830
    (3, 3): 'Kunigunda',  # story 3.2
    (3, 4): 'Adrian',
    (3, 5): 'Konon',  # also Conon (story 3.2)
    (3, 6): 'Ebba',
    (3, 7): 'Perpetua',  # before 1901: Felicitas had gone; Thomas av Aquino went when Perpetua returned
    (3, 8): 'Filemon',
    (3, 9): 'Fyrtio martyrer',
    (3, 10): 'Apollonius',  # Aurora (1790s) went earlier (story 3.2)
    (3, 11): 'Vindicianus',  # also Vindician; Rosina went in the 1600s
    (3, 12): 'Viktoria',
    (3, 15): 'Kristofer',  # earlier Christopher or Christofer (story 3.2)
    (3, 17): 'Gertrud',
    (3, 19): 'Josef',
    (3, 20): 'Joakim',
    (3, 21): 'Benedictus och Bengt',  # almanac before 1901: Benedictus eller Benediktus och Bengt
    (3, 22): 'Viktor',
    (3, 24): 'Gabriel',
    (3, 25): 'Vårfrudagen',  # märkesdag; almanac before 1901: Marie bebådelsedag
    (3, 27): 'Rupert',  # story 3.2
    (3, 29): 'Jonas och Jon',  # story 3.2
    (4, 1): 'Harald',  # story 3.2
    (4, 3): 'Ferdinand',  # story 3.2
    (4, 4): 'Ambrosius',
    (4, 5): 'Irenes och Irene',
    (4, 6): 'Vilhelm',  # replaced Sixtus in 1721
    (4, 8): 'Perpetuus',  # story 3.2
    (4, 10): 'Hezekiel',  # story 3.2
    (4, 12): 'Julius',
    (4, 13): 'Justinus',
    (4, 14): 'Tiburtiusdagen',  # märkesdag; almanac before 1901: Tiburtius
    (4, 15): 'Olympias',  # almanac before 1901: Olympias eller Olympiades
    (4, 16): 'Patrik',  # story 3.2
    (4, 18): 'Valerian',  # almanac before 1901: Valerian eller Valerianus
    (4, 23): 'Georgius',  # story 3.2
    (4, 24): 'Albertina',  # story 3.2
    (4, 25): 'Markus',
    (4, 28): 'Ture',  # almanac before 1901: Ture och (på 1790-talet) Tore
    (4, 30): 'Valborgsmässoafton',  # märkesdag; almanac before 1901: Mariana och Valborgsmässoafton
    (5, 1): 'Filippus',  # replaced Philippus och Iacobus before 1901
    (5, 2): 'Athanasius',  # story 3.2
    (5, 3): 'Korsmässa',  # märkesdag; almanac before 1901: Korsmässa eller Korsmässa om våren
    (5, 4): 'Monika',  # story 3.2
    (5, 5): 'Gotthard',  # story 3.2
    (5, 6): 'Sigismund',  # story 3.2
    (5, 7): 'Stanislaus',  # story 3.2
    (5, 8): 'Akatius',  # Åke only at times before 1901 (story 3.2)
    (5, 10): 'Esbjörn',
    (5, 11): 'Mamertus',  # Natanael (1770s) and Måns (1790s) went earlier (story 3.2)
    (5, 12): 'Charlotta',
    (5, 13): 'Servatius',
    (5, 14): 'Korona',  # also Corona; Kristian (1660s) and Cornelia (1790s) went earlier
    (5, 15): 'Sofia',  # story 3.2
    (5, 18): 'Eriksmässa',  # märkesdag; almanac before 1901: Erik
    (5, 19): 'Potentia',  # almanac before 1901: Potentia eller Potentiana
    (5, 20): 'Karolina',  # story 3.2
    (5, 25): 'Urbanus',
    (5, 26): 'Vilhelmina',  # story 3.2
    (5, 30): 'Basilius',  # story 3.2
    (5, 31): 'Petronella',  # story 3.2
    (6, 1): 'Nikodemus',
    (6, 5): 'Bonifatius',  # story 3.2
    (6, 6): 'Gustav',  # almanac before 1901: Gustav eller Gustaf; the national day (flag day from 1916) is later than 1901
    (6, 8): 'Salomon',
    (6, 9): 'Primus',  # Felicianus went long before 1901 (story 3.2)
    (6, 10): 'Svante',
    (6, 11): 'Barnabas',  # Eskil moved to 12 juni long before 1901 (story 3.2)
    (6, 12): 'Eskil',  # almanac before 1901: Eskil eller Escillus
    (6, 15): 'Vitus',  # Modestus went long before 1901
    (6, 16): 'Justina',  # replaced Cyricus
    (6, 17): 'Botolf',
    (6, 18): 'Leontius',  # story 3.2
    (6, 19): 'Gervasius',  # Protasius only at times; Jöns (1790s) went earlier (story 3.2)
    (6, 21): 'Albanus',
    (6, 22): 'Paulinus',  # replaced Tio tusen riddare early
    (6, 23): 'Midsommarafton',  # märkesdag (fixed on 23 juni until 1952); almanac before 1901: Adolf (story 3.2)
    (6, 24): 'Midsommardagen',  # märkesdag; almanac before 1901: Johannes Döparens dag
    (6, 27): 'Crescens',  # story 3.2
    (6, 28): 'Leo',  # story 3.2
    (6, 29): 'Petrus',  # replaced Petri och Pauli dag before 1901
    (6, 30): 'Martialis',  # Commemoratio Sancti Pauli went early (story 3.2)
    (7, 1): 'Aron',  # story 3.2
    (7, 2): 'Marie besökelse',
    (7, 3): 'Anatolius',  # story 3.2
    (7, 4): 'Ulrika',  # story 3.2
    (7, 5): 'Melker',
    (7, 6): 'Esaias',  # story 3.2
    (7, 7): 'Klas',
    (7, 8): 'Kilian',
    (7, 10): 'Canutus',
    (7, 12): 'Herman',  # story 3.2
    (7, 13): 'Joel',  # story 3.2
    (7, 14): 'Fokas',  # story 3.2
    (7, 15): 'Apostlarnas delning',  # story 3.2
    (7, 17): 'Alexius',  # story 3.2
    (7, 18): 'Fredrik',
    (7, 19): 'Sara',
    (7, 20): 'Margareta',
    (7, 21): 'Johanna',  # story 3.2
    (7, 22): 'Magdalena',  # Maria Magdalena shortened before 1901
    (7, 23): 'Emma',
    (7, 24): 'Kristina',  # almanac before 1901: Kristina eller Christina
    (7, 25): 'Jakobsmässa',  # märkesdag; almanac before 1901: Jakobus
    (7, 26): 'Martha',
    (7, 27): 'Sjusovaredagen',  # märkesdag (Sjusovardagen in the source), name as in the story 3.1 plan; almanac before 1901: Sju sovare och Seved
    (7, 28): 'Botwid',
    (7, 29): 'Olofsmässa',  # märkesdag; almanac before 1901: Olof och Olofsmässa eller Olsmäss
    (8, 1): 'Petri fängelse',
    (8, 4): 'Aristarchus',  # story 3.2
    (8, 5): 'Dominicus',  # Osvald went before 1901; Didrik (1790s) went earlier (story 3.2)
    (8, 6): 'Sixtus',  # story 3.2
    (8, 7): 'Donatus',  # Detlof (1700s) went earlier (story 3.2)
    (8, 9): 'Romanus',  # Roland went in the 1600s
    (8, 10): 'Larsmäss',  # märkesdag; almanac before 1901: Laurentius
    (8, 11): 'Susanna',
    (8, 12): 'Klara',
    (8, 13): 'Hippolitus',  # story 3.2
    (8, 15): 'Vårfrudag',
    (8, 17): 'Verner',
    (8, 19): 'Magnus',
    (8, 20): 'Samuel',  # story 3.2
    (8, 22): 'Henrietta',
    (8, 23): 'Zakeus',
    (8, 24): 'Bartelsmässa',  # märkesdag; almanac before 1901: Bartolomeus
    (8, 25): 'Lovisa',  # replaced Ludowicus in 1750
    (8, 26): 'Zephyrinus',  # story 3.2
    (8, 28): 'Augustinus',  # story 3.2
    (9, 1): 'Egidius',  # Gideon (1700s) and Gillis (1790s) went earlier
    (9, 8): 'Mormässa',  # folk name of Marie födelsedag, 1620–1900 (story 3.2)
    (9, 9): 'Augusta',  # story 3.2
    (9, 11): 'Protus',  # Hyacinthus went long before 1901 (story 3.2)
    (9, 14): 'Korsmässa',  # also Korsmässa om hösten (story 3.2)
    (9, 15): 'Natanael och Gustava',  # story 3.2
    (9, 16): 'Eufemia',  # story 3.2
    (9, 17): 'Lambert',  # story 3.2
    (9, 18): 'Metodius',
    (9, 19): 'Fredrika',  # story 3.2
    (9, 20): 'Fausta',  # story 3.2
    (9, 21): 'Matteus',  # story 3.2
    (9, 22): 'Maurits',  # story 3.2
    (9, 23): 'Tekla',  # Tage (1790s) went earlier
    (9, 25): 'Kleofas',  # story 3.2
    (9, 28): 'Leonard',  # story 3.2
    (9, 29): 'Mickelsmäss',  # märkesdag; almanac before 1901: Mikael
    (9, 30): 'Hieronymus',  # replaced by Helge in 1901
    (10, 1): 'Remigius',
    (10, 2): 'Ludvig',  # story 3.2
    (10, 4): 'Frans',  # story 3.2
    (10, 5): 'Placidus',
    (10, 7): 'Birgitta',  # Brita (1790s) went earlier
    (10, 8): 'Demetrius',  # story 3.2
    (10, 9): 'Dionysius',  # story 3.2
    (10, 11): 'Probus',  # story 3.2
    (10, 14): 'Calixtus',  # story 3.2
    (10, 15): 'Hedvig',
    (10, 16): 'Gallus',  # Gullik (1790s) went earlier
    (10, 17): 'Antoinetta',  # story 3.2
    (10, 18): 'Lukas',  # story 3.2
    (10, 21): 'Ursula',  # story 3.2
    (10, 23): 'Severin',  # story 3.2
    (10, 24): 'Evergistus',
    (10, 25): 'Krispin',  # story 3.2
    (10, 28): 'Simon och Judas',
    (10, 31): 'Qvintinus',  # story 3.2
    (11, 1): 'Allhelgonadagen',  # märkesdag; almanac before 1901: Alla helgons dag
    (11, 2): 'Tobias',  # story 3.2
    (11, 4): 'Amatius',  # story 3.2
    (11, 8): 'Villehad',  # story 3.2
    (11, 9): 'Teodor',
    (11, 10): 'Martin Luther',
    (11, 11): 'Mårten biskop',
    (11, 13): 'Kristian',  # story 3.2
    (11, 16): 'Edmund',
    (11, 20): 'Pontus',
    (11, 21): 'Heliodorus',  # Marie offring went before 1901
    (11, 23): 'Klemens',
    (11, 24): 'Kristogonus',  # story 3.2
    (11, 25): 'Katarina',
    (11, 29): 'Saturninus',
    (11, 30): 'Andersmässa',  # märkesdag; almanac before 1901: Andreas och Anders
    (12, 1): 'Oskar',  # story 3.2
    (12, 2): 'Beata',  # story 3.2
    (12, 4): 'Barbara',  # Barbro only at times before 1901 (story 3.2)
    (12, 6): 'Nikolaus',  # Nils went before 1901
    (12, 7): 'Agaton',  # story 3.2
    (12, 8): 'Marie avlelse',  # story 3.2
    (12, 9): 'Anna',
    (12, 11): 'Daniel',  # story 3.2
    (12, 13): 'Lucia',
    (12, 21): 'Tomasmäss',  # märkesdag; almanac before 1901: Tomas apostel
    (12, 24): 'Julafton',  # märkesdag; almanac before 1901: Adam och Eva
    (12, 25): 'Juldagen',
    (12, 26): 'Annandag jul',  # märkesdag; almanac before 1901: Stefan
    (12, 27): 'Johannes',
    (12, 28): 'Menlösa barns dag',
    (12, 29): 'Tomas biskop',  # Gunnar (1790s) went earlier
    (12, 30): 'David',
    (12, 31): 'Nyårsafton',  # märkesdag; almanac before 1901: Sylvester
}

# Movable feasts: a pattern on the lower-cased feast with spaces and hyphens removed,
# and the name to use. Checked in order; the first match wins.
MOVABLE_FEASTS: list[tuple[str, str]] = [
    (r"^annandagp[aå]sk", "Annandag påsk"),
    (r"^p[aå]sk", "Påskdagen"),
    (r"^ping", "Pingstdagen"),
    (r"^advent", "Advent"),
    (r"^l[aå]ngfredag", "Långfredagen"),
    (r"^trefaldighet", "Trefaldighetssöndagen"),
    (r"^b[oöa]n[ea]?(s[oö]ndag|dag)", "Bönsöndagen"),
    (r"^fastlag", "Fastlagen"),
    (r"^fastan$", "Fastan"),
    (r"^palme?s[oö]ndag", "Palmsöndagen"),
    (r"^kristihimmelsf[aä]rd", "Kristi himmelsfärdsdag"),
    (r"^askonsdag", "Askonsdagen"),
    (r"^dymmelonsdag", "Dymmelonsdagen"),
    (r"^dymmelveck", "Dymmelveckan"),
    (r"^(helgelekamen?|corpuschristi)", "Kristi lekamens dag"),
    (r"^vitas[oö]ndag", "Vita söndag"),
    (r"^(jul(e|en)?dag(h|en)?|jwledagh|jul)$", "Juldagen"),
    # Other languages (story 3.2): German, English, French, Italian, Dutch, Danish,
    # Norwegian and Polish spellings, after the Swedish ones so those keep their names.
    (r"^(ostermontag|eastermonday|lundidep[aâ]ques)$", "Annandag påsk"),
    (r"^(eastereve|[ck]harsamstag|samedisaint)$", "Påskafton"),
    (r"^(oster(n|tag|sonntag)?|easter(day|sunday)?|p[aâ]ques|pasqua|pasen|paaske|p[aå]ske|wielkanoc)$", "Påskdagen"),
    (r"^(pfingstmontag|whitmonday|lundidepentec[oô]te)$", "Annandag pingst"),
    (r"^(eveofwhitsun|pfingstabend)$", "Pingstafton"),
    (r"^(pfingst(en|sonntag|tag|ag)?|whit(sun(day|tide)?|sunday)|pentecost|pentec[oô]te|pentecoste|pinsdag|pinse"
     r"|zesłanieduchaświętego)$", "Pingstdagen"),
    (r"^(christi)?(himmelfahrt(stag)?|auff?ahrt|auffertag|ascension(day)?|ascensione|assenzi[uü]|wniebowstąpienie)$",
     "Kristi himmelsfärdsdag"),
    (r"^([ck]h?arfreitag|goodfriday|vendredisaint|wielkipiątek|stillerfreitag)$", "Långfredagen"),
    # In older English "Holy Thursday" is Ascension Day (Inwards, p. 64, row a06094).
    (r"^holythursday$", "Kristi himmelsfärdsdag"),
    (r"^(gr[üu]n(er)?donnerstag|jeudisaint)$", "Skärtorsdagen"),
    (r"^(palm(sonntag|sunday|tag|arum|es[øo]ndag|zondag)?|rameaux|dimanchedesrameaux)$", "Palmsöndagen"),
    (r"^(aschermittwoch|ashwednesday|wstępnaśroda|mercredidescendres)$", "Askonsdagen"),
    (r"^(fastnacht(s?tag|sdienstag)?|altfas+nacht|shrove(tuesday|tide)|mardigras|carnaval|zapustnaniedziela)$",
     "Fastlagen"),
    (r"^(lent|car[eê]me|fasten)$", "Fastan"),
    (r"^(dreifaltigkeit(ssonntag)?|trinitatis(sonntag)?|trinit[eé]|trinitysunday)$", "Trefaldighetssöndagen"),
    (r"^(fro?h?nleichnam|corporischristi|bożeciało|f[eê]tedieu)$", "Kristi lekamens dag"),
    (r"^adwent$", "Advent"),
    (r"^(christmas(day)?|christ(tag|fest)|weihnacht(en|stag)?|natale|no[eë]l|nou[eé])$", "Juldagen"),
    (r"^(newyear'?sday|kalendenjanuarii|jaarsdag|premieriourdel'an|neujahr(stag)?)$", "Nyårsdagen"),
    # Weekdays: the whole string, with an optional old -h and the definite -en.
    (r"^m[aå]ndagh?(en)?$", "Måndag"),
    (r"^tisdagh?(en)?$", "Tisdag"),
    (r"^onsdagh?(en)?$", "Onsdag"),
    (r"^torsdagh?(en)?$", "Torsdag"),
    (r"^fredagh?(en)?$", "Fredag"),
    (r"^l[oö]rdagh?(en)?$", "Lördag"),
    (r"^s[oö]ndagh?(en)?$", "Söndag"),
    (r"^(montag|monday|lundi)$", "Måndag"),
    (r"^(dienstag|tuesday|mardi)$", "Tisdag"),
    (r"^(mittwoch|wednesday|mercredi|mercold[eé])$", "Onsdag"),
    (r"^(donnerstag|thursday|jeudi|zioba)$", "Torsdag"),
    (r"^(freitag|friday|vendredi|dibendr[eè]s)$", "Fredag"),
    (r"^(samstag|saturday|sam[eé]di|sabato|sabado|s[ao]terdag)$", "Lördag"),
    (r"^(sonntag|sunday|dimanche)$", "Söndag"),
]

WEEKDAYS = {"Måndag", "Tisdag", "Onsdag", "Torsdag", "Fredag", "Lördag", "Söndag"}

# A string naming several feasts, such as "långfredagen; pingst" or "Pingst/Pärsmäss".
SEVERAL = re.compile(r"[;/,]|\soch\s", re.IGNORECASE)


def swedish_date(month: int, day: int) -> str:
    """``(7, 27)`` as ``27 juli``."""
    return f"{day} {MONTHS[month - 1]}"


def day_name(month: int, day: int) -> str:
    """The old Swedish name of a modern date. Raises ``KeyError`` for a date not in the
    table, rather than inventing a name."""
    try:
        return DAY_NAMES[(month, day)]
    except KeyError:
        raise KeyError(f"no old Swedish day name for {swedish_date(month, day)} in vaderlore.daynames.DAY_NAMES; "
                       "add it from the source named in the module") from None


def movable_feast(feast: str) -> str | None:
    """The one name of a movable feast or weekday as the rows spell it, or ``None`` if
    unknown or if the string names several. A parenthesised gloss such as
    "Jul (weekday)" is ignored."""
    key = re.sub(r"\([^)]*\)", "", feast or "")
    if SEVERAL.search(key):
        return None
    key = re.sub(r"[\s\-.]+", "", key.lower())
    if not key:
        return None
    for pattern, name in MOVABLE_FEASTS:
        if re.search(pattern, key):
            return name
    return None


def is_weekday(name: str | None) -> bool:
    """True for a day name that is a weekday (from ``movable_feast``)."""
    return name in WEEKDAYS
