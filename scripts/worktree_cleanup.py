"""Retire idle temporary checkouts with verified ancestry and a local recovery bundle."""
import argparse
import hashlib
import json
import os
import re
import stat
import subprocess
import tempfile
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path

QUIET = 3600
GIT = r"C:\Program Files\Git\cmd\git.exe" if os.name == "nt" else "git"
MAIN = "refs/remotes/origin/main"
ORIGIN = "https://github.com/jbergmann56/sports-betting.git"


class Hold(Exception):
    """Expected reason to keep a checkout intact."""


def require(ok, reason):
    if not ok:
        raise Hold(reason)


def git(root, *args, ok=(0,)):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="Never")
    cmd = [GIT, "--no-optional-locks", "--no-replace-objects", "-c", "core.fsmonitor=false",
           "-c", "credential.interactive=false", *map(str, args)]
    result = subprocess.run(cmd, cwd=root, env=env, capture_output=True, timeout=180)
    if result.returncode not in ok:
        raise RuntimeError(f"git {args[0]} failed ({result.returncode})")
    return result.stdout.decode("utf-8").rstrip("\n")


def latest(root):
    git(root, "fetch", "--no-tags", "--no-recurse-submodules", "--no-write-fetch-head",
        "origin", "refs/heads/main:" + MAIN)
    return git(root, "rev-parse", MAIN)


def worktrees(root):
    records = {}
    for block in git(root, "worktree", "list", "--porcelain", "-z").split("\0\0"):
        if block:
            fields = dict(line.partition(" ")[::2] for line in block.split("\0") if line)
            records[Path(fields["worktree"])] = fields
    return records


def digest(data):
    return hashlib.sha256(data).hexdigest()


def regular(path):
    info = path.lstat()
    require(not stat.S_ISLNK(info.st_mode) and
            not getattr(info, "st_file_attributes", 0) & 1024, "link or junction")
    return info


def exact(path):
    require(path.is_absolute() and path.resolve(strict=True) == path, "redirected path")
    for part in [path, *path.parents]:
        regular(part)


def files(folder):
    for path in folder.iterdir():
        info = regular(path)
        if stat.S_ISDIR(info.st_mode):
            yield from files(path)
        else:
            require(stat.S_ISREG(info.st_mode), "special file")
            yield path, info


def dependencies(folder):
    """Check Windows process and task references without storing their command lines."""
    script = r"""
$ErrorActionPreference = 'Stop'
$target = $env:CHECKOUT_NAME
$items = @(Get-CimInstance Win32_Process | ForEach-Object { $_.ExecutablePath; $_.CommandLine })
$tasks = @(Get-ScheduledTask)
if (!$items.Count -or !$tasks.Count) { throw 'Inventory unavailable' }
foreach ($t in $tasks) {
    foreach ($a in $t.Actions) { $items += @($a.Execute, $a.Arguments, $a.WorkingDirectory) }
}
if ($items | Where-Object { $_ -and $_.IndexOf($target,[StringComparison]::OrdinalIgnoreCase) -ge 0 }) {
    'in use'
} else { 'clear' }
"""
    shell = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    result = subprocess.run([shell, "-NonInteractive", "-NoProfile", "-Command", script],
                            capture_output=True, timeout=90, check=True,
                            env=dict(os.environ, CHECKOUT_NAME=folder.name))
    require(result.stdout.strip() == b"clear", "process or scheduled task references checkout")


def blob_id(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def inspect(root, path, row, main, check, *, final=False):
    ref, head = row.get("branch", ""), row.get("HEAD", "")
    require(path != root, "primary")
    require("locked" not in row and "prunable" not in row, "locked or missing")
    require(path.parent == root.parent / ".worktrees" / root.name, "outside temporary folder")
    require(ref.startswith(("refs/heads/feature/", "refs/heads/codex/", "refs/heads/research/")),
            "protected or detached")
    require(not re.search(r"runtime|deploy|production", path.name + " " + ref, re.I),
            "runtime or deployment")
    exact(path)
    require(Path(git(path, "rev-parse", "--show-toplevel")) == path and
            Path(git(path, "rev-parse", "--path-format=absolute", "--git-common-dir")) == root / ".git",
            "repository mismatch")
    require(git(path, "symbolic-ref", "HEAD") == ref and git(root, "rev-parse", ref) == head,
            "checkout changed")
    require(git(root, "merge-base", head, main, ok=(0, 1)) == head, "unmerged")
    admin = Path(git(path, "rev-parse", "--absolute-git-dir"))
    require(admin.parent == root / ".git/worktrees", "unexpected administrative directory")
    exact(admin)
    history = git(path, "reflog", "show", "--format=%H %gs", "HEAD").splitlines()
    require(history and history[0].startswith(head + " commit") and
            any(not h.startswith(head) for h in history), "no completed topic commit")
    if final:
        check_use(root, path, check)
    require(not git(path, "status", "--porcelain=v1", "-uall"), "local changes")
    require(all(entry.startswith("H ") for entry in git(path, "ls-files", "-v", "-z").split("\0")
                if entry), "hidden index flags")
    tracked = {}
    for record in git(path, "ls-files", "--stage", "-z").split("\0"):
        if record:
            index, name = record.split("\t", 1)
            mode, oid, stage = index.split()
            require(mode in {"100644", "100755"} and stage == "0", "nonstandard index")
            tracked[name] = oid
    ignored = set(git(path, "ls-files", "--others", "--ignored", "--exclude-standard",
                      "-z").split("\0")) - {""}
    fingerprint = hashlib.sha256()
    db_hash = None
    cache = {}
    for f, info in sorted(files(path)):
        rel = f.relative_to(path).as_posix()
        if rel in ignored:
            ignored.remove(rel)
            if rel == "data/history.sqlite":
                source = root / rel
                require(source.exists(), "no retained history database")
                exact(source)
                db_hash = digest(f.read_bytes())
                require(db_hash == digest(source.read_bytes()), "unique history database")
            else:
                require(f.parent.name == "__pycache__" and f.suffix == ".pyc",
                        "unverified ignored files")
                cache[rel] = digest(f.read_bytes())
        elif rel != ".git":
            require(rel in tracked, "untracked files")
            oid = tracked.pop(rel)
            data = f.read_bytes()
            # Git status can miss changes with a preserved mtime or a clean filter.
            fingerprint.update(hashlib.sha256(data).digest())
            if blob_id(data) != oid:
                require(blob_id(data.replace(b"\r\n", b"\n")) == oid, "working bytes differ")
        fingerprint.update(repr((rel, info.st_size, info.st_mtime_ns)).encode())
    require(not tracked and not ignored, "incomplete file inventory")
    metadata = {}
    for f, info in sorted(files(admin)):
        rel = f.relative_to(admin).as_posix()
        require(rel in {"HEAD", "ORIG_HEAD", "index", "logs/HEAD", "gitdir", "commondir",
                        "COMMIT_EDITMSG", "FETCH_HEAD"}, "operation or private worktree state")
        metadata[rel] = digest(f.read_bytes())
    require("logs/HEAD" in metadata, "no local history")
    reachable = set(git(path, "rev-list", head).splitlines())
    require(all(h.split(" ", 1)[0] in reachable for h in history), "unmerged local history")
    if "ORIG_HEAD" in metadata:
        require((admin / "ORIG_HEAD").read_text().strip() in reachable, "unmerged original HEAD")
    if not final:
        check_use(root, path, check)
    return dict(branch=ref, head=head, admin=str(admin), metadata=metadata,
                files=fingerprint.hexdigest(), history_sha256=db_hash, cache=cache)


def check_use(root, path, check):
    check(path)
    # Look for indirect launches in project scripts as well as direct task references.
    for directory in (root, path):
        hits = git(directory, "grep", "-i", "-l", "-F", "-e", path.name, "--", "*.cmd", "*.ps1",
                   "*.bat", "*.py", "*.toml", "*.yaml", "*.yml", "*.json", ok=(0, 1))
        require(not hits, "project file references checkout")


def archive(root, path, snapshot, directory, main):
    directory.mkdir()
    bundle = directory / "branch.bundle"
    git(root, "bundle", "create", bundle, snapshot["branch"])
    git(root, "bundle", "verify", bundle)
    admin = Path(snapshot["admin"])
    records = directory / "metadata.zip"
    commits = set()
    with zipfile.ZipFile(records, "x", compression=zipfile.ZIP_DEFLATED) as z:
        for rel, sha in snapshot["metadata"].items():
            data = (admin / rel).read_bytes()
            require(digest(data) == sha, "metadata changed during archive")
            z.writestr(rel, data)
            if rel in ("logs/HEAD", "ORIG_HEAD"):
                for line in data.splitlines():
                    for oid in line.split()[:2]:
                        if re.fullmatch(b"[0-9a-f]{40}", oid) and int(oid, 16):
                            commits.add(oid.decode())
        for rel, sha in snapshot["cache"].items():
            data = (path / rel).read_bytes()
            require(digest(data) == sha, "cache changed during archive")
            z.writestr("cache/" + rel, data)
    with zipfile.ZipFile(records) as z:
        require(all(digest(z.read("cache/" + k)) == v for k, v in snapshot["cache"].items()),
                "cache verification failed")
        require(all(digest(z.read(k)) == v for k, v in snapshot["metadata"].items()),
                "archive metadata mismatch")
    with tempfile.TemporaryDirectory(dir=directory) as tmp:
        git(tmp, "init", "--bare", "-q")
        ref = snapshot["branch"]
        git(tmp, "fetch", "--no-tags", bundle, ref + ":" + ref)
        git(tmp, "fsck", "--full", "--no-reflogs")
        require(git(tmp, "rev-parse", ref) == snapshot["head"], "restore mismatch")
        require(commits <= set(git(tmp, "rev-list", ref).splitlines()), "unmerged local history")
    evidence = dict(snapshot, main=main, checkout=str(path),
                    bundle_sha256=digest(bundle.read_bytes()), zip_sha256=digest(records.read_bytes()))
    (directory / "verified.json").write_text(json.dumps(evidence, indent=2), encoding="utf-8")
    return evidence


def save(path, value):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(value, indent=2), encoding="utf-8")
    temp.replace(path)


def sweep(root, store, *, apply=False, check=dependencies, clock=time.time):
    exact(root)
    exact(root / ".git")
    store.mkdir(parents=True, exist_ok=True)
    exact(store)
    state = store / "observed.json"
    now = clock()
    previous = json.loads(state.read_text(encoding="utf-8")) if state.exists() else {}
    # A failed run must never count as an uninterrupted observation.
    if apply:
        save(state, {})
    main = latest(root)
    report = {"main": main, "apply": apply, "checkouts": {}}
    pending = {}
    for path, row in worktrees(root).items():
        key = str(path)
        entry = report["checkouts"][key] = {"head": row.get("HEAD"), "branch": row.get("branch")}
        try:
            snap = inspect(root, path, row, main, check)
            old = previous.get(key, {})
            since = now
            if old.get("snapshot") == snap and 0 <= now - old["last"] <= 3600:
                since = old["since"]
            if not apply or now - since < QUIET:
                pending[key] = dict(snapshot=snap, since=since, last=now)
                entry.update(status="observing" if apply else "eligible in preview", since=since)
                continue
            folder = store / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ-")
                              + snap["head"][:12])
            entry["archive"] = str(folder)
            evidence = archive(root, path, snap, folder, main)
            require(latest(root) == main, "main changed during archive")
            current = worktrees(root).get(path)
            require(current == row and inspect(root, path, current, main, check, final=True) == snap,
                    "checkout changed during archive")
            require(digest((folder / "branch.bundle").read_bytes()) == evidence["bundle_sha256"]
                    and digest((folder / "metadata.zip").read_bytes()) == evidence["zip_sha256"],
                    "backup changed")
            require(git(path, "rev-parse", "HEAD") == snap["head"] and
                    git(path, "symbolic-ref", "HEAD") == snap["branch"],
                    "branch changed during verification")
            git(path, "merge-base", "--is-ancestor", "HEAD", MAIN)
            git(root, "worktree", "remove", path)
            if path.exists() or path in worktrees(root) or git(root, "rev-parse", snap["branch"]) != snap["head"]:
                raise RuntimeError("post-removal verification failed")
            entry.update(status="removed")
            save(folder / "removed.json", entry)
        except Hold as exc:
            entry.update(status="kept", reason=str(exc))
        except Exception as exc:
            entry.update(status="error", reason=error_message(exc))
    if apply:
        save(state, pending)
    return report


def error_message(exc):
    # Never log the remote URL, credentials, process inventory or raw Git stderr.
    return str(exc) if isinstance(exc, (RuntimeError, Hold)) else type(exc).__name__


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="observe and retire verified idle checkouts")
    args = parser.parse_args()
    if os.name != "nt":
        parser.error("Windows task and process checks required")
    import msvcrt
    root = Path(r"C:\Github\Sports-Betting")
    store = Path.home() / "Sports-Betting-Archives" / "automatic"
    store.mkdir(parents=True, exist_ok=True)
    exact(store)
    with (store / "cleanup.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        try:
            require(git(root, "remote", "get-url", "origin") == ORIGIN, "unexpected origin")
            report = sweep(root, store, apply=args.apply)
            failed = any(e["status"] == "error" for e in report["checkouts"].values())
        except Exception as exc:
            report = {"error": error_message(exc)}
            failed = True
        report["utc"] = datetime.now(timezone.utc).isoformat()
        report["script_sha256"] = digest(Path(__file__).read_bytes())
        save(store / ("latest.json" if args.apply else "preview.json"), report)
        with (store / (report["utc"][:7] + ".jsonl")).open("a", encoding="utf-8") as log:
            log.write(json.dumps(report) + "\n")
        if os.sys.stdout:
            print(json.dumps(report, indent=2))
        return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
