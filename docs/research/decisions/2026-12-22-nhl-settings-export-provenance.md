# November settings export and NHL registry provenance

December 22, PR base 4eacbf0f2bb8d8fe910717be3927c7a06b80373a. Inspect the private project-level Gambling/outputs/GAMBLING_PROJECT_SETTINGS_EXPORT_20261128.zip as an alternative source for the original frozen registry. The outer SHA-256 is 9ced52e82c115d172e2542118c77a08167e84ac3a9850249cd9f7621f55b5138. All 65 listed member SHA-256 values matched; the checksum file itself is the 66th member. Neither historical composite prefix nor SEGMENT_ROUTER appears in any member, case-insensitive. None of the 146 reference-index names contains both NHL and segment. These checks describe the actual export; they do not establish what may reside outside it.

The local configuration registry (SHA-256 cf0f0a782cf3e819291e90221068ec49d3fe10a0cc37c5de7452d1bec150b7e6) labels itself 2026-11-17.audit.1 and chat_evidence_only. Both NHL entries point to the same [Gambling Model overview conversation](https://chatgpt.com/c/6adfd6ea-a168-83ea-97ca-49b504cbeaa4). The November 18 assistant message 303f25c3-3846-4049-ac8d-6e038078a0a4 discusses a comparison on 11 November 17 games, after outcomes. Treat its statistics as a lead for original forecast records; this check independently scored zero games. The phase V2 registry (fd90bfb9fc00f15a5d9607380c2de1f0e4b947316b3616005d54deefcec9a590) lists the three dated Day-0 market IDs and the V15 totals challenger. Its NHL entry explicitly records an absent executable runner and unavailable source inputs. The separate directional authority registry has a November 23 governance date and distinct actual/paper source cutoffs. Each artifact has a documented different purpose from the sought historical v0.1 dispatch rules.

Reproduce using the following Python from the repository root, passing the settings ZIP as the argument. Preserve the member bytes. This is an identity audit with no holdout, clustering, multiple-testing, or tier assignment. The frozen replay still requires a dated complete rule payload, dispatch order and eligible pregame inputs. Next trace original row-level forecast artifacts behind the cited comparison before admitting any additional external-baseline games.

```python
import hashlib, json, sys, zipfile
from pathlib import Path
path = Path(sys.argv[1])
print(hashlib.sha256(path.read_bytes()).hexdigest())
with zipfile.ZipFile(path) as z:
    members = set(z.namelist())
    checks = dict(line.split(None, 1)[::-1] for line in
                  z.read("SHA256SUMS.txt").decode().splitlines() if line.strip())
    assert set(checks) == members - {"SHA256SUMS.txt"}
    assert all(hashlib.sha256(z.read(n)).hexdigest() == h for n,h in checks.items())
    markers = (b"pl_early_composite", b"ou_late_over_consensus", b"segment_router")
    assert not any(m in z.read(n).lower() for n in members for m in markers)
    refs = json.loads(z.read("REFERENCE_INDEX.json"))
    print(len(refs), [r["name"] for r in refs if all(
        k in r["name"].lower() for k in ("nhl","segment"))])
    for n in sorted(members):
        if n.endswith("model_registry.json"):
            print(n, hashlib.sha256(z.read(n)).hexdigest())
```

Verification: the replay above passed; python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q passed all 10 registry audit tests.
