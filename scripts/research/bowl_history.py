"""Retrieve and freeze ESPN FBS schedules, preserving every distinct observation."""

import gzip
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from time import sleep
from urllib.request import urlopen

URL = "https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard"
SEASONS = [y for y in range(2015, 2026) if y != 2020]


def read(root, year, week, fetch=False):
    phase = 3 if week == "post" else 2
    url = f"{URL}?dates={year}&seasontype={phase}&week={1 if phase == 3 else week}&groups=80&limit=500"
    name = root / f"{year}_{week}.json.gz"
    receipt = name.with_suffix(".receipt")
    if fetch and not name.exists():
        for retry in range(3):
            try:
                with urlopen(url, timeout=25) as response:
                    raw = response.read()
                observed = datetime.now(timezone.utc).isoformat()
                json.loads(raw)["events"]
                break
            except (OSError, ValueError, KeyError):
                if retry == 2:
                    raise
                sleep(2**retry)
        with gzip.open(name, "xb") as f:
            f.write(raw)
        with receipt.open("x") as f:
            json.dump(dict(url=url, observed=observed, sha256=hashlib.sha256(raw).hexdigest()), f)
        sleep(0.25)
    info = json.loads(receipt.read_bytes())
    raw = gzip.decompress(name.read_bytes())
    if info["url"] != url or hashlib.sha256(raw).hexdigest() != info["sha256"]:
        raise ValueError(name)
    rows = json.loads(raw)["events"]
    if any(e["season"]["year"] != year or e["season"]["type"] != phase for e in rows):
        raise ValueError(f"Unexpected season in {name}")
    return rows


if __name__ == "__main__":
    root = Path(sys.argv[1])
    root.mkdir(exist_ok=True, parents=True)
    for year in SEASONS:
        for week in [*range(1, 16), "post"]:
            try:
                print(year, week, len(read(root, year, week, fetch=True)), flush=True)
            except (OSError, ValueError, KeyError) as exc:
                print(year, week, "ERROR", exc, flush=True)
