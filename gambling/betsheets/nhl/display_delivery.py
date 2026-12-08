"""Publish a read-only in-chat view of the manifest-pinned scoring ledger."""
import argparse
import csv
import io
import json
import os
import tempfile
from pathlib import Path

from gambling.betsheets.display import display_view
from . import delivery, pasted_board as pb
from .display_adapter import normalize
from .publication import publish_new

FILENAME = "display_view.json"


def payload(rows, *, slate_date, source_path, source_sha256, counts):
    normalized = normalize(rows, slate_date=slate_date)
    view = display_view(normalized)
    gs = [r for r in normalized if r["market"].startswith("GS ")]
    observed = dict(all_rows=len(normalized), positive_rows=view["total_signals"],
                    gs_rows=len(gs))
    if observed != counts:
        raise ValueError("display coverage differs from accepted scoring")
    return dict(format="nhl-display-view/1", slate_date=slate_date,
                source_path=source_path, source_sha256=source_sha256,
                counts=observed, live_certified=False, view=view, grand_salami=gs)


def publish(root):
    """Verify accepted inputs, then publish without overwriting prior output."""
    root = Path(root).resolve()
    plan, receipt, _ = delivery.load_verified(root)
    source = plan["all_rows_path"]
    raw = delivery.safe(root, source).read_bytes()
    digest = pb.sha(raw)
    if digest != plan["inputs"][source]:
        raise ValueError("display source checksum mismatch")
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline="")))
    result = payload(rows, slate_date=receipt["date"], source_path=source,
                     source_sha256=digest, counts=plan["counts"])
    with tempfile.TemporaryDirectory(prefix="display-", dir=root) as stage:
        path = Path(stage) / FILENAME
        path.write_text(json.dumps(result, indent=2, allow_nan=False), encoding="utf-8")
        publish_new(path, root / FILENAME)
    return result


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--run-dir", type=Path, required=True)
    publish(p.parse_args(argv).run_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
