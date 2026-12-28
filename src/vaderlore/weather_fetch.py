"""Fetch today's weather for the start page: ``uv run vaderlore-weather`` (story 7.6).

Reads ``weather.toml``, asks SMHI for each town's forecast and, for the towns compared
with history, yesterday's observations and the snow depth, and writes
``<out>/vader/idag.json``. The site's own ``weather.js`` shows the file; the visitor's
browser never calls SMHI (NFR-PRIV-01).

SMHI's forecast starts at the coming hour, so a run late in the day holds only the rest of
it. The forecast hours of today and tomorrow are kept in the file, and ``--previous`` gives
the file published by the run before: its hours fill in the ones already past.

A source that fails, answers with something else than JSON or gives 9999 is left out, and
the command still succeeds: it must never stop the deploy (NFR-OPS-01).
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import tomllib
import urllib.request
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from vaderlore.graph import REPO_ROOT

CONFIG = REPO_ROOT / "weather.toml"
SWEDEN = ZoneInfo("Europe/Stockholm")
MISSING = 9999
# A day with forecast hours for at least this many of its hours is shown as a whole day.
FULL_DAY = 22
# A town whose forecast is older than this is not carried over (the page hides it too).
MAX_AGE = timedelta(hours=6)
TIME = "%Y-%m-%dT%H:%M:%SZ"
# snow1g's names, by the short names the file uses.
FIELDS = {"t": "air_temperature", "p": "precipitation_amount_mean",
          "r": "probability_of_precipitation", "m": "cloud_area_fraction"}

Fetch = Callable[[str], bytes]


def fetch_url(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "vaderlore"})
    with urllib.request.urlopen(request, timeout=10) as response:
        return response.read()


def _number(value: object) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) and abs(number) != MISSING else None


def _utc(text: str) -> datetime:
    return datetime.strptime(text, TIME).replace(tzinfo=UTC)


def _local_date(text: str) -> date:
    return _utc(text).astimezone(SWEDEN).date()


def forecast_hours(data: dict) -> dict[str, dict]:
    """The forecast points by UTC time; ``s`` is the start of the precipitation interval."""
    points = {}
    for item in data["timeSeries"]:
        point = {key: _number(item["data"].get(name)) for key, name in FIELDS.items()}
        point = {key: value for key, value in point.items() if value is not None}
        _utc(item["time"])
        point["s"] = item.get("intervalParametersStartTime", item["time"])
        _utc(point["s"])
        points[item["time"]] = point
    return points


def day_forecast(hours: dict[str, dict], today: date) -> dict | None:
    """The forecast of ``today``: mean, lowest and highest temperature, precipitation sum
    and highest probability, mean cloud cover. ``heldag`` says whether the hours cover the
    day; without that there is no mean."""
    at = [p for time, p in hours.items() if _local_date(time) == today]
    temps = [p["t"] for p in at if "t" in p]
    if not temps:
        return None
    full = len(temps) >= FULL_DAY
    rain = [p["p"] for p in hours.values() if "p" in p and _local_date(p["s"]) == today]
    chance = [p["r"] for p in at if "r" in p]
    cloud = [p["m"] for p in at if "m" in p]
    out = {"heldag": full, "min": round(min(temps), 1), "max": round(max(temps), 1)}
    if full:
        out["medel"] = round(sum(temps) / len(temps), 1)
    if rain:
        out["nederbord"] = round(sum(rain), 1)
    if chance:
        out["sannolikhet"] = round(max(chance))
    if cloud:
        out["moln"] = round(sum(cloud) / len(cloud))
    return out


def sun(day: date, lat: float, lon: float) -> dict[str, str]:
    """Sunrise, sunset (Swedish time) and day length, by the sunrise equation; good to a
    couple of minutes at these latitudes."""
    days = (day - date(2000, 1, 1)).days - lon / 360
    anomaly = math.radians((357.5291 + 0.98560028 * days) % 360)
    centre = 1.9148 * math.sin(anomaly) + 0.02 * math.sin(2 * anomaly) + 0.0003 * math.sin(3 * anomaly)
    longitude = math.radians((math.degrees(anomaly) + centre + 282.9372) % 360)
    transit = days + 0.0053 * math.sin(anomaly) - 0.0069 * math.sin(2 * longitude)
    declination = math.asin(math.sin(longitude) * math.sin(math.radians(23.4397)))
    phi = math.radians(lat)
    hour = math.acos((math.sin(math.radians(-0.833)) - math.sin(phi) * math.sin(declination))
                     / (math.cos(phi) * math.cos(declination)))
    half = hour / (2 * math.pi)
    noon = datetime(2000, 1, 1, 12, tzinfo=UTC)
    rise, set_ = (noon + timedelta(days=transit + d, seconds=30) for d in (-half, half))
    minutes = round(half * 2 * 24 * 60)
    return {"upp": f"{rise.astimezone(SWEDEN):%H:%M}", "ner": f"{set_.astimezone(SWEDEN):%H:%M}",
            "langd": f"{minutes // 60} h {minutes % 60} min"}


def _observations(fetch: Fetch, url: str) -> tuple[str, list[dict]]:
    """(station name, values) of one observation series; a quiet station gives no values."""
    data = json.loads(fetch(url))
    return data["station"]["name"], data.get("value") or []


def _observed(fetch: Fetch, template: str, parameter: int, station: str, day: date,
              scale: float = 1) -> tuple[str, float] | None:
    """(station name, value) of ``day``; ``None`` when there is none."""
    url = template.format(parameter=parameter, station=station)
    try:
        name, values = _observations(fetch, url)
        for item in values:
            # Daily values name their day in "ref"; snow depth has only a time.
            on = item.get("ref") or datetime.fromtimestamp(item["date"] / 1000, UTC).date().isoformat()
            if on == day.isoformat():
                value = _number(item["value"])
                return None if value is None else (name, round(value * scale, 1))
    except Exception as exc:  # any failure leaves the value out
        print(f"warning: {url}: {exc}", file=sys.stderr)
    return None


def _previous(fetch: Fetch, source: str | None) -> dict:
    """The file of the run before (a URL or a path); empty when there is none."""
    if not source:
        return {}
    try:
        raw = fetch(source) if "://" in source else Path(source).read_bytes()
        data = json.loads(raw)
        return data if isinstance(data, dict) else {}
    except Exception as exc:
        print(f"warning: no earlier file from {source}: {exc}", file=sys.stderr)
        return {}


def collect(config: dict, now: datetime, fetch: Fetch = fetch_url, previous: str | None = None) -> dict | None:
    """The content of ``idag.json``, or ``None`` when no town has a forecast."""
    today = now.astimezone(SWEDEN).date()
    yesterday = today - timedelta(days=1)
    before = _previous(fetch, previous)
    towns, hours = [], {}
    for town in config["town"]:
        tid = town["id"]
        try:
            kept = dict(before["timmar"][tid])
            fetched = before_time = next(o["hamtad"] for o in before["orter"] if o["id"] == tid)
            kept = {time: point for time, point in kept.items()
                    if today <= _local_date(time) <= today + timedelta(days=1) and _local_date(point["s"])}
            age = now - _utc(before_time)
        except Exception:  # nothing earlier, or not in the form this version writes
            kept, fetched, age = {}, None, None
        url = config["smhi"]["forecast"].format(lon=town["lon"], lat=town["lat"])
        try:
            fresh = forecast_hours(json.loads(fetch(url)))
            if not fresh:
                raise ValueError("an empty forecast")
            kept.update({time: point for time, point in fresh.items()
                         if today <= _local_date(time) <= today + timedelta(days=1)})
            fetched = now.strftime(TIME)
        except Exception as exc:
            print(f"warning: {url}: {exc}", file=sys.stderr)
            if age is None or age > MAX_AGE:
                continue
        forecast = day_forecast(kept, today)
        if forecast is None:
            continue
        observed = town.get("observations")
        out = {"id": tid, "namn": town["name"], "historik": bool(observed), "hamtad": fetched,
               "sol": sun(today, town["lat"], town["lon"]), "prognos": forecast}
        if observed:
            template = config["smhi"]["observations"]
            for key, parameter, variable in (("temp", 2, "temperature"), ("nederbord", 5, "precipitation")):
                found = _observed(fetch, template, parameter, observed[variable], yesterday)
                if found:
                    out.setdefault("igar", {"datum": yesterday.isoformat()}).update(
                        {key: found[1], f"{key}_station": found[0]})
            for day in (today, yesterday):
                found = _observed(fetch, template, 8, observed["snow"], day, scale=100)
                if found:
                    out["sno"] = {"datum": day.isoformat(), "station": found[0], "cm": found[1]}
                    break
        towns.append(out)
        hours[tid] = kept
    if not towns:
        return None
    return {"hamtad": now.strftime(TIME), "datum": today.isoformat(), "orter": towns, "timmar": hours}


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(prog="vaderlore-weather", description=__doc__.splitlines()[0])
    parser.add_argument("--out", default=str(REPO_ROOT / "site"), help="the built site (default: site/)")
    parser.add_argument("--previous", default=None, help="URL or path of the idag.json published before")
    args = parser.parse_args(argv)

    # One memo per run: a snow or precipitation series is asked for once (SMHI's fair use).
    memo: dict[str, bytes] = {}

    def fetch(url: str) -> bytes:
        if url not in memo:
            memo[url] = fetch_url(url)
        return memo[url]

    config = tomllib.loads(CONFIG.read_text(encoding="utf-8"))
    data = collect(config, datetime.now(UTC), fetch, args.previous)
    if data is None:
        print("warning: no forecast for any town; no file written, so the page hides the corner")
        return 0
    path = Path(args.out) / "vader" / "idag.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")
    print(f"OK: {len(data['orter'])} towns written to {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
