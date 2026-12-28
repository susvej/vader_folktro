"""Fail unless the newest snapshot is recent.

Reads `restic snapshots --json` on standard input. Usage: snapshot_age.py MAX_DAYS
"""

import json
import re
import sys
from datetime import datetime, timedelta, timezone


def parse_time(text):
    # restic writes nanoseconds; datetime takes microseconds.
    text = re.sub(r"(\.\d{6})\d+", r"\1", text).replace("Z", "+00:00")
    return datetime.fromisoformat(text)


def main(argv):
    max_age = timedelta(days=float(argv[1]))
    snapshots = json.load(sys.stdin)
    if not snapshots:
        print("::error::there is no snapshot")
        return 1
    newest = max(parse_time(s["time"]) for s in snapshots)
    age = datetime.now(timezone.utc) - newest
    print(f"{len(snapshots)} snapshots, the newest from {newest:%Y-%m-%d %H:%M %Z}")
    if age > max_age:
        print(f"::error::the newest snapshot is older than {argv[1]} days")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
