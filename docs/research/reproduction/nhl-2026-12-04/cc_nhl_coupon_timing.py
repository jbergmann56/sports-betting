"""Reproduce the Common Crawl coupon timing screen on cached WARC byte ranges."""
import argparse
import base64
import csv
import gzip
import hashlib
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
FIELDS = "capture,url,warc_sha256,event_link,seconds_to_nominal_start,price_elements".split(",")


def payload(record, cache):
    blob = (cache / (record["warc_sha256"] + ".warc.gz")).read_bytes()
    if len(blob) != int(record["length"]) or hashlib.sha256(blob).hexdigest() != record["warc_sha256"]:
        raise ValueError("compressed WARC digest or length mismatch")
    header, http = gzip.decompress(blob).split(b"\r\n\r\n", 1)
    length = int(re.search(rb"(?im)^Content-Length: (\d+)", header)[1])
    body = http[:length].split(b"\r\n\r\n", 1)[1]
    if base64.b32encode(hashlib.sha1(body).digest()).decode() != record["digest"]:
        raise ValueError("indexed HTTP payload digest mismatch")
    return body


def coupons(cache):
    with (HERE / "cc_nhl_warc_manifest.csv").open(newline="") as source:
        for r in csv.DictReader(source):
            body = payload(r, cache)
            if r["mime"] != "text/html":
                continue
            capture = datetime.strptime(r["timestamp"], "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
            for el in BeautifulSoup(body, "html.parser").select("sp-coupon"):
                prices = el.select(".bet-price")
                links = {a["href"] for a in el.select("a[href]")
                         if re.search(r"/hockey/nhl/[^/?]+-20\d{10}$", a["href"])}
                if not prices or len(links) != 1:
                    continue
                link = links.pop()
                nominal = datetime.strptime(link[-12:], "%Y%m%d%H%M").replace(tzinfo=ZoneInfo("America/New_York"))
                yield (r["timestamp"], r["url"], r["warc_sha256"], link,
                       int((nominal - capture).total_seconds()), len(prices))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(FIELDS)
    writer.writerows(coupons(parser.parse_args().cache))
