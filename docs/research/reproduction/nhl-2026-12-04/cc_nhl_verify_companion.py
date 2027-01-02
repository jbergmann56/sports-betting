"""Verify the WARC request paired with each schedule-matched NHL page."""
import argparse
import csv
import gzip
import hashlib
import json
from email.parser import BytesHeaderParser
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent


def header_and_content(path, size, digest):
    raw = path.read_bytes()
    if len(raw) != size or hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"invalid compressed WARC member {path.name}")
    header, content = gzip.decompress(raw).split(b"\r\n\r\n", 1)
    return BytesHeaderParser().parsebytes(header.split(b"\r\n", 1)[1]), content


def verify(cache):
    with (HERE / "cc_nhl_warc_manifest.csv").open(newline="") as source:
        pages = {r["warc_sha256"]: r for r in csv.DictReader(source)}
    manifest = json.loads((HERE / "cc_nhl_companion_requests.json").read_text())
    for m in manifest:
        page = pages[m["response_sha256"]]
        page_sha = m["response_sha256"]
        request_sha = m["request_sha256"]
        resp, _ = header_and_content(cache / (page_sha + ".warc.gz"), int(page["length"]), page_sha)
        req, http = header_and_content(cache / (request_sha + ".request.warc.gz"), m["length"], request_sha)
        if resp["WARC-Concurrent-To"] != req["WARC-Record-ID"] or req["WARC-Record-ID"] != m["concurrent_to"]:
            raise ValueError("mismatched concurrent record IDs")
        if req["WARC-Type"] != "request" or resp["WARC-Type"] != "response":
            raise ValueError("unexpected WARC types")
        if not (req["WARC-Target-URI"] == resp["WARC-Target-URI"] == page["url"] == m["request_url"]):
            raise ValueError("different request target")
        method, target, version = http.split(b"\r\n", 1)[0].decode().split()
        expected = urlsplit(page["url"])
        expected_target = expected.path + ("?" + expected.query if expected.query else "")
        if method != "GET" or target != expected_target or not version.startswith("HTTP/"):
            raise ValueError("unexpected HTTP request line")
    return len(manifest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    print(verify(parser.parse_args().cache))
