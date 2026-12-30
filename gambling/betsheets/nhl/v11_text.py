"""Reading frozen V11 output files (2026-12-29).

The frozen V11 scorer writes its CSVs with the Windows default code page. Most days they are plain ASCII, but a
history label such as "MARKET/SIDE ONLY — NOT MODEL" carries an em dash, which cp1252 writes as byte 0x97. Reading
that file as UTF-8 failed the 12/29 4:30 PM NHL run (``UnicodeDecodeError ... byte 0x97``). The frozen runtime is not
changed; its files are read as UTF-8 (with or without a BOM) and, only if that fails, as cp1252, both strict, so a
genuinely corrupt file still fails loudly. Values are unchanged apart from the decoding.
"""
from __future__ import annotations

import csv
import io
from pathlib import Path


def read_text(path) -> str:
    raw = Path(path).read_bytes()
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1252")


def read_csv(path) -> tuple[list[str], list[dict]]:
    r = csv.DictReader(io.StringIO(read_text(path), newline=""))
    rows = list(r)
    return list(r.fieldnames or []), rows
