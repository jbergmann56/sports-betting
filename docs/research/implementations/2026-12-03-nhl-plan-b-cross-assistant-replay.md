# NHL Plan B cross-assistant replay handoff

**Target release:** merged NHL Plan B on `sport/nhl`
**Current merged commit:** `f35eb2148a67647a2d77583512668a98671e7aba`

This handoff is the final independent reproducibility gate. It must be executed by a second assistant or a separately controlled checkout. A replay by the same assistant/runtime is useful regression evidence but does not satisfy this gate.

## Required clean-runtime commands

From a clean checkout of `jbergmann56/sports-betting` at the target commit:

```bash
git checkout f35eb2148a67647a2d77583512668a98671e7aba
python --version
python -m unittest discover -s tests -v
python -m gambling audit
python -m gambling replay --date 2026-11-11
```

The independent report must record:

- assistant/runtime identity and operating system;
- target commit SHA and Python version;
- exact commands and exit codes;
- total tests passed/failed/skipped;
- audit result and replay result;
- any output/hash differences from the repository accepted evidence.

Do not provide credentials, private account databases, or live wager data. Do not modify frozen model artifacts or promote PuckCast/official-result evidence. A successful report may close this reproducibility gate; a mismatch must be recorded as a separate defect without changing the production scorer.
