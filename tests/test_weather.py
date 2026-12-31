"""Story 7.6: today's weather beside the same date in the past.

The SMHI responses in ``fixtures/weather/`` were recorded on 2026-12-28 and trimmed to the
last values (observations) and the fields used (forecast, from 28 December 20:00 UTC)."""

import json
import shutil
import subprocess
import tomllib
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pytest

from vaderlore import weather_fetch as wf
from vaderlore.site import WEATHER_FILE
from vaderlore.weather_history import history_files

SAMPLES = Path(__file__).parent / "fixtures" / "weather"
CONFIG = tomllib.loads(wf.CONFIG.read_text(encoding="utf-8"))
EVENING = datetime(2026, 12, 28, 20, 10, tzinfo=UTC)  # 21:10 in Sweden on the 28th
NIGHT = datetime(2026, 12, 28, 23, 10, tzinfo=UTC)    # 00:10 in Sweden on the 29th


def sample(name: str) -> bytes:
    return (SAMPLES / f"{name}.json").read_bytes()


def smhi(url: str) -> bytes:
    if "metfcst" in url:
        return sample("forecast")
    parameter = url.split("/parameter/")[1].split("/")[0]
    return sample({"2": "temperature", "5": "precipitation", "8": "snow"}[parameter])


def towns(data: dict) -> dict[str, dict]:
    return {town["id"]: town for town in data["orter"]}


def down(url: str) -> bytes:
    raise OSError("SMHI is not there")


# --- the fetch ----------------------------------------------------------------------------

def test_the_five_towns_and_history_only_for_two():
    found = towns(wf.collect(CONFIG, EVENING, smhi))
    assert list(found) == ["stockholm", "uppsala", "sodertalje", "vasteras", "norrtalje"]
    stockholm = found["stockholm"]
    assert stockholm["igar"] == {"datum": "2026-12-27", "temp": 6.3, "nederbord": 0.5,
                                 "temp_station": "Stockholm-Observatoriekullen A",
                                 "nederbord_station": "Stockholm-Observatoriekullen A"}
    assert stockholm["sno"] == {"datum": "2026-12-28", "cm": 0.0, "station": "Stockholm-Observatoriekullen A"}
    assert all(not found[t]["historik"] and "igar" not in found[t] and "sno" not in found[t]
               for t in ("sodertalje", "vasteras", "norrtalje"))


def test_late_in_the_day_there_is_no_mean_of_the_day():
    forecast = towns(wf.collect(CONFIG, EVENING, smhi))["stockholm"]["prognos"]
    assert not forecast["heldag"] and "medel" not in forecast and forecast["min"] <= forecast["max"]


def test_a_whole_day_has_a_mean():
    forecast = towns(wf.collect(CONFIG, NIGHT, smhi))["stockholm"]["prognos"]
    assert forecast["heldag"] and forecast["min"] <= forecast["medel"] <= forecast["max"]
    assert 0 <= forecast["moln"] <= 8


def test_the_file_of_the_run_before_fills_in_the_hours_gone_by(tmp_path):
    first = wf.collect(CONFIG, NIGHT, smhi)
    (tmp_path / "idag.json").write_text(json.dumps(first), encoding="utf-8")
    later = json.loads(sample("forecast"))
    later["timeSeries"] = [t for t in later["timeSeries"] if t["time"] >= "2026-12-29T12:00:00Z"]

    def fetch(url):
        return json.dumps(later).encode() if "metfcst" in url else smhi(url)

    noon = datetime(2026, 12, 29, 11, 10, tzinfo=UTC)
    assert not towns(wf.collect(CONFIG, noon, fetch))["stockholm"]["prognos"]["heldag"]
    filled = towns(wf.collect(CONFIG, noon, fetch, str(tmp_path / "idag.json")))["stockholm"]["prognos"]
    assert filled["heldag"] and filled["medel"] == towns(first)["stockholm"]["prognos"]["medel"]


@pytest.mark.parametrize("answer", [down, lambda url: b"<html>404</html>", lambda url: b'{"timeSeries": []}'])
def test_smhi_down_or_answering_nonsense_gives_no_file_and_no_failure(tmp_path, monkeypatch, answer):
    monkeypatch.setattr(wf, "fetch_url", answer)
    assert wf.main(["--out", str(tmp_path)]) == 0
    assert not (tmp_path / "vader").exists()


def test_the_command_writes_the_file(tmp_path, monkeypatch):
    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return NIGHT

    monkeypatch.setattr(wf, "datetime", Clock)
    monkeypatch.setattr(wf, "fetch_url", smhi)
    assert wf.main(["--out", str(tmp_path), "--previous", str(tmp_path / "nothing.json")]) == 0
    written = json.loads((tmp_path / "vader" / "idag.json").read_text(encoding="utf-8"))
    assert written["datum"] == "2026-12-29" and len(written["orter"]) == 5


def test_one_town_down_the_others_stay():
    def fetch(url):
        return down(url) if "lat/59.758" in url else smhi(url)

    assert list(towns(wf.collect(CONFIG, EVENING, fetch))) == ["stockholm", "uppsala", "sodertalje", "vasteras"]


def test_a_forecast_that_fails_keeps_the_last_one_for_six_hours(tmp_path):
    (tmp_path / "idag.json").write_text(json.dumps(wf.collect(CONFIG, EVENING, smhi)), encoding="utf-8")
    path = str(tmp_path / "idag.json")

    def fetch(url):
        return down(url) if "metfcst" in url else smhi(url)

    kept = towns(wf.collect(CONFIG, EVENING + timedelta(hours=1), fetch, path))
    assert kept["stockholm"]["hamtad"] == "2026-12-28T20:10:00Z"
    assert wf.collect(CONFIG, EVENING + timedelta(hours=7), fetch, path) is None


def test_quiet_stations_and_missing_values_are_left_out():
    broken = json.loads(sample("forecast"))
    for item in broken["timeSeries"]:
        item["data"]["precipitation_amount_mean"] = 9999

    def fetch(url):
        if "metfcst" in url:
            return json.dumps(broken).encode()
        if "parameter/2/" in url:
            return b'{"station": {"name": "Tyst"}, "value": []}'
        if "parameter/8/" in url:
            return b"<html>406</html>"
        return smhi(url)

    stockholm = towns(wf.collect(CONFIG, EVENING, fetch))["stockholm"]
    assert "nederbord" not in stockholm["prognos"] and "sno" not in stockholm
    assert "temp" not in stockholm["igar"] and stockholm["igar"]["nederbord"] == 0.5


@pytest.mark.parametrize("day, rise, set_", [(date(2026, 12, 28), "08:44", "14:54"),
                                             (date(2027, 6, 21), "03:31", "22:08")])
def test_sunrise_and_sunset_in_stockholm(day, rise, set_):
    found = wf.sun(day, 59.3417, 18.0549)
    for value, expected in ((found["upp"], rise), (found["ner"], set_)):
        minutes = [int(h) * 60 + int(m) for h, m in (value.split(":"), expected.split(":"))]
        assert abs(minutes[0] - minutes[1]) <= 3, found


# --- the history --------------------------------------------------------------------------

@pytest.fixture(scope="module")
def history(real_graph):
    return {path: json.loads(content) for path, content in history_files(real_graph.data, real_graph.base).items()}


def test_there_is_a_file_for_every_date(history):
    assert len(history) == 366 and "vader/02-29.json" in history


def test_each_figure_names_its_station_and_years(history):
    for data in history.values():
        assert set(data["orter"]) == {"stockholm", "uppsala"}
        for town in data["orter"].values():
            for figure in town.values():
                assert figure["station"] and figure["fran"] <= figure["till"] <= 2025


def test_the_temperatures_of_28_december(history):
    temp = history["vader/12-28.json"]["orter"]["uppsala"]["temp"]
    values = [v for v in temp["varden"] if v is not None]
    assert len(temp["varden"]) == temp["till"] - temp["fran"] + 1 and temp["fran"] == 1722
    assert temp["kallast"][0] == min(values) and temp["varmast"][0] == max(values)
    assert temp["medel"] == round(sum(values) / len(values), 1)
    snow = history["vader/12-28.json"]["orter"]["stockholm"]["sno"]
    assert 0 < snow["snoar"] <= snow["ar"] <= snow["till"] - snow["fran"] + 1


# --- the page's script --------------------------------------------------------------------

# A document holding the placeholder and the shown diary heading, and a fetch that answers
# from the given files. Prints what the script made of them.
RUNNER = """
const [files, now, script] = JSON.parse(require("fs").readFileSync(0, "utf8"));
const asked = [];
function node(tag) {
  return {tag, children: [], attributes: {}, textContent: "", hidden: false, clientWidth: 0,
    append(...c) { this.children.push(...c); }, after(c) { this.moved = c; },
    setAttribute(n, v) { this.attributes[n] = String(v); }, addEventListener() {},
    getBoundingClientRect() { return {left: 0, width: 360}; }};
}
const corner = node("div"); corner.hidden = true;
const heading = node("h2");
global.document = {createElement: node, createElementNS: (_, t) => node(t),
  getElementById: () => corner, querySelector: () => heading};
Date.now = () => Date.parse(now);
global.fetch = url => { asked.push(url);
  return Promise.resolve({ok: url in files, status: url in files ? 200 : 404,
                          json: () => Promise.resolve().then(() => JSON.parse(files[url]))}); };
function text(n) { return [n.textContent, n.attributes["aria-label"] || "", ...n.children.map(text)].join(" "); }
function count(n, cls) { return (n.attributes.class === cls ? 1 : 0) + n.children.reduce((s, c) => s + count(c, cls), 0); }
function folds(n) {
  const own = n.tag === "details" && n.attributes.class === "fold"
    ? [{heading: text(n.children[0]).trim(), level: n.children[0].children[0].tag,
        open: "open" in n.attributes || !!n.open, text: n.children.slice(1).map(text).join(" ")}] : [];
  return own.concat(...n.children.map(folds));
}
// What the reader sees before opening anything: a closed details shows only its summary.
function visible(n) {
  const children = n.tag === "details" ? n.children.slice(0, 1) : n.children;
  return [n.textContent, ...children.map(visible)].join(" ");
}
eval(script);
setTimeout(() => console.log(JSON.stringify({hidden: corner.hidden, moved: heading.moved === corner,
  text: text(corner), visible: visible(corner), folds: folds(corner),
  today: count(corner, "today"), asked})), 50);
"""
NODE = pytest.mark.skipif(shutil.which("node") is None, reason="Node is not installed")


def run(files: dict[str, str], now: datetime) -> dict:
    script = WEATHER_FILE.read_text(encoding="utf-8")
    done = subprocess.run(["node", "-e", RUNNER], input=json.dumps([files, now.strftime(wf.TIME), script]),
                          capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(done.stdout)


@pytest.fixture(scope="module")
def files(real_graph):
    """Today's file (28 December shown as a whole day) and the history of two dates."""
    built = history_files(real_graph.data, real_graph.base)
    data = wf.collect(CONFIG, NIGHT, smhi)
    out = {"/vader/idag.json": json.dumps(data)}
    for name in ("12-28", "12-29"):
        out[f"/vader/{name}.json"] = built[f"vader/{name}.json"].decode()
    return out


@NODE
def test_fresh_data_shows_the_corner_under_the_heading(files):
    shown = run(files, NIGHT)
    assert not shown["hidden"] and shown["moved"] and shown["today"] == 2
    for words in ("Källa: SMHI", "bearbetade av oss", "Ungefärlig jämförelse", "rekord för dygnets medeltemperatur",
                  "Stockholms temperaturserie", "Uppsalas temperaturserie", "1756–2025", "Ingen snö",
                  "som har ett mätvärde", "Solen 29 december", "Södertälje"):
        assert words in shown["text"], words


@NODE
def test_the_details_are_folded_and_closed(files):
    shown = run(files, NIGHT)
    found = {f["heading"]: f for f in shown["folds"]}
    assert [(f["heading"], f["level"]) for f in shown["folds"]] == [
        ("Termer", "h4"), ("Metod", "h4"), ("Uppsala", "h4"), ("Solen 29 december", "h3")]
    assert not any(f["open"] for f in shown["folds"])
    for heading, words in (("Termer", "Risk: högsta risken"), ("Metod", "Ungefärlig jämförelse"),
                           ("Metod", "I diagrammen är varje prick"), ("Uppsala", "1722–2025"),
                           ("Solen 29 december", "Dagens längd")):
        assert words in found[heading]["text"], words
        assert words not in shown["visible"], words
        assert shown["text"].count(words) == found[heading]["text"].count(words), words  # moved, not copied
    for words in ("Prognos för 29 december", "Stockholm", "Uppsala", "Källa: SMHI", "1756–2025"):
        assert words in shown["visible"], words


@NODE
def test_the_part_of_a_day_note_stays_visible(files):
    data = json.loads(files["/vader/idag.json"])
    data["orter"][0]["prognos"]["heldag"] = False
    shown = run({**files, "/vader/idag.json": json.dumps(data)}, NIGHT)
    assert "* Gäller bara en del av dagen." in shown["visible"]


@NODE
def test_after_midnight_the_data_keeps_its_own_date(files):
    shown = run(files, NIGHT + timedelta(hours=5))
    assert shown["asked"] == ["/vader/idag.json", "/vader/12-29.json", "/vader/12-28.json"]
    assert "Prognos för 29 december" in shown["text"]


@NODE
def test_old_missing_or_unreadable_data_hides_the_corner(files):
    for broken, now in ((files, NIGHT + timedelta(hours=7)), ({}, NIGHT),
                        ({"/vader/idag.json": "<html>"}, NIGHT), ({"/vader/idag.json": "{}"}, NIGHT)):
        shown = run(broken, now)
        assert shown["hidden"] and not shown["moved"], broken.keys()


@NODE
def test_a_missing_value_9999_is_not_shown(files):
    data = json.loads(files["/vader/idag.json"])
    for town in data["orter"]:
        town["prognos"]["moln"] = town["prognos"]["nederbord"] = 9999
    assert "9999" not in run({**files, "/vader/idag.json": json.dumps(data)}, NIGHT)["text"]


def test_the_script_reads_only_this_sites_weather_files():
    script = WEATHER_FILE.read_text(encoding="utf-8")
    body = script.split('"use strict";')[1]
    for name in ("XMLHttpRequest", "sendBeacon", "WebSocket", "Storage", "cookie", "indexedDB",
                 "location", "Image", "innerHTML"):
        assert name not in body, name
    assert body.count("fetch(") == 1 and 'json("/vader/' in body
    assert "http" not in body.replace("http://www.w3.org/2000/svg", "")
