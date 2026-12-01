"""Checksum-pinned, database-free bridge to the R13 NCAAFB research runtime."""
from __future__ import annotations
import argparse
import hashlib
import io
import json
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

ARCHIVE_SHA = "01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247"
MEMBER_COUNT = 56
MANIFEST = "IMPORT_SHA256SUMS"

def sha(data):
    return hashlib.sha256(data).hexdigest()

def verified_members(archive):
    raw = Path(archive).read_bytes()
    if sha(raw) != ARCHIVE_SHA:
        raise ValueError("R13 archive checksum mismatch")
    files = {}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        for entry in z.infolist():
            name = PurePosixPath(entry.filename)
            if (name.is_absolute() or ".." in name.parts or '\\' in entry.orig_filename
                    or entry.is_dir() or str(name) != entry.filename
                    or (entry.external_attr >> 16) & 0o170000 == 0o120000
                    or entry.filename in files):
                raise ValueError("Unsafe or duplicate archive member")
            files[entry.filename] = z.read(entry)
    hashes = {}
    for line in files[MANIFEST].decode("utf-8").splitlines():
        digest, name = line.split("  ", 1)
        if name in hashes:
            raise ValueError("Duplicate manifest member")
        hashes[name] = digest
    if len(files) != MEMBER_COUNT or set(files) != set(hashes) | {MANIFEST}:
        raise ValueError("R13 manifest coverage mismatch")
    for name, digest in hashes.items():
        if sha(files[name]) != digest:
            raise ValueError("R13 member checksum mismatch: " + name)
    return files

def run(archive, *, day, week, board, schedule, cutoff, observed, output,
        aliases=None, retrospective=False, cash_registry=None, spplus_forecasts=None,
        provider_capture=None, final_receipts=None, schedule_extension=None,
        extension_observed=None, xlsx=False, cash_evidence=None):
    files = verified_members(archive)
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError(output)
    if xlsx and cash_evidence is None:
        raise ValueError("Excel requires an explicit private cash evidence CSV")
    if cash_evidence is not None and not xlsx:
        raise ValueError("Cash evidence is only used by the Excel renderer")
    with tempfile.TemporaryDirectory(prefix="ncaafb-r13-") as tmp:
        root = Path(tmp)
        for name, data in files.items():
            dest = root / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        if cash_evidence is not None:
            (root / "evidence/cash_exact_contract_segments.csv").write_bytes(Path(cash_evidence).read_bytes())
        cmd = [sys.executable, str(root / "tools/daily.py"), "--date", day,
               "--week", str(week), "--board", str(Path(board).resolve()),
               "--schedule", str(Path(schedule).resolve()), "--cutoff", cutoff,
               "--source-observed", observed, "--output-dir", str(output)]
        for flag, value in (("aliases", aliases), ("cash-registry", cash_registry),
                            ("spplus-forecasts", spplus_forecasts), ("provider-capture", provider_capture),
                            ("final-receipts", final_receipts), ("schedule-extension", schedule_extension)):
            if value is not None:
                cmd += ["--" + flag, str(Path(value).resolve())]
        if extension_observed is not None:
            cmd += ["--extension-observed", extension_observed]
        if retrospective:
            cmd.append("--retrospective")
        if xlsx:
            cmd.append("--xlsx")
        subprocess.run(cmd, cwd=root, check=True)
        receipt = json.loads((output / "run_receipt.json").read_text())
        if receipt.get("production") != "NO" or receipt.get("status") != "COMPLETE_RESEARCH_ONLY":
            raise ValueError("Unexpected runtime authority or status")
        return receipt

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive", required=True, type=Path)
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("verify")
    r = sub.add_parser("run")
    for flag in ("date", "board", "schedule", "cutoff", "source-observed", "output"):
        r.add_argument("--" + flag, required=True)
    r.add_argument("--week", type=int, required=True)
    for flag in ("aliases", "cash-registry", "spplus-forecasts", "provider-capture",
                 "final-receipts", "schedule-extension", "extension-observed", "cash-evidence"):
        r.add_argument("--" + flag)
    r.add_argument("--retrospective", action="store_true")
    r.add_argument("--xlsx", action="store_true")
    a = p.parse_args()
    if a.command == "verify":
        print(json.dumps({"archive_sha256": ARCHIVE_SHA, "verified_files": len(verified_members(a.archive)),
                          "production": "NO"}, indent=2))
        return
    options = vars(a).copy()
    options.pop("command")
    options["day"] = options.pop("date")
    options["observed"] = options.pop("source_observed")
    print(json.dumps(run(**options), indent=2))

if __name__ == "__main__":
    main()
