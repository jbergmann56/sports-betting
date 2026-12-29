# Automatic worktree cleanup on Windows

The Windows task **Sports-Betting worktree cleanup** checks for merges every 15 minutes as the signed-in user. It runs on AC power and can catch up when available. No administrator rights, passwords, GitHub webhook or always-on server are needed. The job fetches only `origin/main`. It never checks out main, deploys code, deletes branches, pushes commits, forces removal, or prunes missing registrations.

## Installation and operation

Run these commands from the reviewed checkout on the Sports-Betting Windows machine.

```powershell
python -B -m unittest discover -s tests -p test_worktree_cleanup.py -v
python -I -B -S scripts/worktree_cleanup.py
.\scripts\register_worktree_cleanup.ps1
Start-ScheduledTask -TaskName 'Sports-Betting worktree cleanup'
Get-ScheduledTaskInfo -TaskName 'Sports-Betting worktree cleanup'
```

The Python command previews and writes a report. Only `--apply` advances the timer or removes a checkout. The installer copies the script under `%LOCALAPPDATA%\Sports-Betting\maintenance` with its SHA-256 in the filename. Reinstall after reviewing updates. A branch switch cannot silently replace the installed script. The default interpreter is `C:\ProgramData\anaconda3\pythonw.exe`. Override with `-Python` if needed. Use Windows PowerShell, the existing Git for Windows installation and the configured HTTPS origin.

## Eligibility and recovery

1. Only direct children of `C:\Github\.worktrees\Sports-Betting` on temporary `feature/`, `codex/` or `research/` branches qualify. A local topic commit must be visible at the tip of the checkout's reflog. A checkout created from main without a topic commit is left alone. Locks, deployments, detached heads, missing worktrees, outside directories and the primary checkout are protected.
2. Git must fetch successfully and prove the tip is an ancestor of the fetched main. Squash merges, rebases, unpublished work, missing history and unusual reflogs can need manual reconciliation. Retain unique work in place for review. Check `latest.json` for the reason.
3. Require unchanged observations spanning at least one hour. Check the working files, metadata, processes, scheduled actions and script references. A change, blocked check or missed observation gap over one hour restarts the wait. Filesystem links, private databases, hidden index flags, conflicts and unfamiliar ignored files stop cleanup. The only allowed ignored files are cached Python bytecode and a `data/history.sqlite` that matches the primary copy by SHA-256. The database remains in the primary checkout.
4. Create a self-contained branch bundle and a ZIP of the local Git records and Python cache files. Restore the bundle to an empty repository, run a full Git integrity check, and verify the branch, logged HEAD commits and checksums. Refresh main and recheck eligibility before ordinary `git worktree remove`. Verify the branch still points to the same commit. No live job or model is started.
5. Keep the archives private. They contain project history and local metadata and have no automatic expiry. The archive is on the same drive and cannot protect against disk failure. Copy it to your protected backup storage. Do not copy Git administrative records into a live checkout.

The root is `%USERPROFILE%\Sports-Betting-Archives\automatic`. Inspect `latest.json`, `preview.json`, monthly JSONL logs and per-retirement folders. Each verified backup has `branch.bundle`, `metadata.zip` and `verified.json`. A successful removal adds `removed.json`. Treat incomplete backups as unverified. A nonzero task exit warrants checking the latest report and task history.

To keep an idle checkout indefinitely, lock it before cleanup. Process and task scans cannot detect every external dependency or open editor. Use the exact path in place of the example.

```powershell
git worktree lock --reason "Long-lived checkout" "C:\Github\.worktrees\Sports-Betting\example"
Disable-ScheduledTask -TaskName 'Sports-Betting worktree cleanup'
```

Unlock a checkout with `git worktree unlock` when appropriate. Re-enable the task with `Enable-ScheduledTask`. To recreate a retired checkout, use `git worktree add <path> <retained-branch>` from the primary checkout. For independent recovery, run `git clone --bare .\branch.bundle .\recovered.git` from the chosen archive folder, then `git -C .\recovered.git fsck --full`.

## Runtime worktrees (2026-12-28)

Redeploys create a new locked `runtime-main-<date>` worktree each time. The cleanup task keeps locked checkouts, so they pile up. `scripts/retire_runtime_worktrees.ps1` lists them; `-Apply` retires them after a typed `yes`. It only touches `runtime-*` worktrees and keeps any worktree a scheduled task names. It also keeps the newest unused one (`-Keep 1`) as the rollback target, and any worktree with local changes or files other than its `data`/`.venv` links and bytecode caches. Junctions are removed before `git worktree remove`, so the main checkout's data and environment are never touched. Commits stay in Git history.
