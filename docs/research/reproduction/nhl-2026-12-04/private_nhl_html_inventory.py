"""Inventory privately saved NHL pages without exporting page or account contents."""
import argparse
import csv
import hashlib
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit

from bs4 import BeautifulSoup

FIELDS = ("collection", "source_file", "sha256", "bytes", "saved_nhl_url", "coupons",
          "price_controls", "nonempty_prices", "event_links", "id_attributes",
          "capture_fields", "api_payload_keys", "companion_files")


def inspect(path, raw):
    html = BeautifulSoup(raw, "html.parser")
    source = re.search(rb"<!--\s*saved from url=\(\d+\)([^\s<>]+)", raw[:8192], re.I)
    url = urlsplit(source[1].decode() if source else "")
    saved_nhl_url = (url.hostname in {"www.bovada.lv", "bovada.lv"} and url.path == "/sports/hockey/nhl")
    coupons = html.select("sp-coupon")
    prices = html.select(".bet-price")
    links = {urlsplit(a.get("href","")).path for el in coupons for a in el.select("a[href]")}
    links = {link for link in links if re.search(r"/hockey/nhl/[^/]+-20\d{10}$", link)}
    id_fields = set()
    for el in coupons:
        for node in (el, *el.find_all()):
            for key, value in node.attrs.items():
                if value and (key == "id" or re.search(r"(event|market|outcome|selection|price)[-_]?id$", key, re.I)):
                    id_fields.add(key)
    capture_keys = ("captureTime", "capturedAt", "scrapedAt", "retrievedAt", "saved date", "Memento-Datetime")
    api_keys = ("displayGroups","marketTypeId","priceId","outcomeId","selectionId")
    lower = raw.lower()
    return (int(saved_nhl_url),
            len(coupons), len(prices), sum(bool(p.get_text(strip=True)) for p in prices), len(links),
            "|".join(sorted(id_fields)), "|".join(k for k in capture_keys if k.lower().encode() in lower),
            "|".join(k for k in api_keys if k.lower().encode() in lower))


def run(root):
    directories = ("bovada-lines", "bovada_scrape/Bovada_Pages", "bovada-lines/Bovada_Pages",
                   "bovada-lines/Daily_Lines", "Daily_Lines")
    parsed = {}
    for directory in directories:
        files = sorted(p for p in (root/directory).iterdir() if p.suffix.lower() in (".htm",".html")
                       and "bovada" in p.name.lower() and re.search("nhl|hockey", p.name, re.I))
        with ThreadPoolExecutor(max_workers=4) as pool:
            for path, raw in zip(files, pool.map(Path.read_bytes, files)):
                digest = hashlib.sha256(raw).hexdigest()
                if digest not in parsed:
                    parsed[digest] = inspect(path, raw)
                companion = path.with_name(path.stem + "_files")
                count = sum(p.is_file() for p in companion.rglob("*")) if companion.is_dir() else 0
                yield (directory, path.name, digest, len(raw), *parsed[digest], count)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_root", type=Path)
    writer = csv.writer(sys.stdout,lineterminator="\n")
    writer.writerow(FIELDS)
    writer.writerows(run(parser.parse_args().data_root))
