"""Generate the small raw fixtures for tests/fixtures/pipeline (story 5.1)."""
import hashlib, io, sys, zipfile
from datetime import date, timedelta
from pathlib import Path

root = Path(sys.argv[1])
raw = root / "data" / "raw"
raw.mkdir(parents=True, exist_ok=True)

def days(a, b):
    d = a
    while d <= b:
        yield d
        d += timedelta(days=1)

def fmt_upp(x):  # Uppsala style: no leading zero, e.g. .9 and -.4
    s = f"{x:.1f}"
    return s.replace("0.", ".", 1) if s.startswith(("0.", "-0.")) else s

# Uppsala: 1999-12-20 .. 2001-03-05, observed = ((ordinal % 41) - 20) / 10, homogenised = observed - 0.3
lines = []
for d in days(date(1999, 12, 20), date(2001, 3, 5)):
    obs = ((d.toordinal() % 41) - 20) / 10
    hom = obs - 0.3
    lines.append(f"{d.year:4d} {d.month:2d} {d.day:2d} {fmt_upp(obs):>5} {fmt_upp(hom):>5} 1")
dat = ("\r\n".join(lines) + "\r\n").encode("ascii")
buf = io.BytesIO()
with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
    info = zipfile.ZipInfo("uppsala_tm_1722_2025.dat", date_time=(2026, 1, 9, 11, 48, 0))
    z.writestr(info, dat)
    info = zipfile.ZipInfo("uppsala_tm_1722-2025.txt", date_time=(2026, 1, 9, 11, 50, 0))
    z.writestr(info, b"Test fixture for the pipeline tests.\r\n")
(raw / "uppsala_tm_1722_2025.zip").write_bytes(buf.getvalue())

# Stockholm: 2003-01-30 .. 2004-03-02; raw missing (-999.0) on 2004-02-02
rows = ["date,raw,homo,adjust,site"]
for d in days(date(2003, 1, 30), date(2004, 3, 2)):
    homo = ((d.toordinal() % 37) - 18) / 10
    raw_v = "-999.0" if d == date(2004, 2, 2) else f"{homo + 0.5:.1f}"
    rows.append(f"{d.isoformat()},{raw_v},{homo:.1f},{homo:.1f},3")
(raw / "stockholm_daily_mean_temperature.csv").write_bytes(("\n".join(rows) + "\n").encode())

# Precipitation, station 97520: 2000-07-20 .. 2001-07-30
head = [
    "Stationsnamn;Stationsnummer;Stationsnät;Mäthöjd (meter över marken)",
    "Uppsala;97520;SMHIs stationsnät;2.0",
    "",
    "Parameternamn;Beskrivning;Enhet",
    "Nederbördsmängd;summa 1 dygn, 1 gång/dygn, kl 06;millimeter",
    "",
    "Tidsperiod (fr.o.m);Tidsperiod (t.o.m);Höjd (meter över havet);Latitud (decimalgrader);Longitud (decimalgrader)",
    "1997-12-01 00:00:00;2026-12-05 03:20:19;23.453;59.8471;17.6320",
    "",
    "Från Datum Tid (UTC);Till Datum Tid (UTC);Representativt dygn;Nederbördsmängd;Kvalitet;;Tidsutsnitt:",
]
body = []
for i, d in enumerate(days(date(2000, 7, 20), date(2001, 7, 30))):
    n = d + timedelta(days=1)
    mm = (d.toordinal() % 13) * 0.7
    q = "Y" if d.month == 8 and d.day == 1 else "G"
    line = f"{d.isoformat()} 06:00:01;{n.isoformat()} 06:00:00;{d.isoformat()};{mm:.1f};{q}"
    if i == 0:
        line += ";;Kvalitetskontrollerade historiska data (utom de senaste 3 mån)"
    body.append(line)
(raw / "smhi-p5-97520-corrected-archive.csv").write_bytes(("\ufeff" + "\n".join(head + body) + "\n").encode("utf-8"))

for p in sorted(raw.iterdir()):
    print(p.name, hashlib.sha256(p.read_bytes()).hexdigest())
