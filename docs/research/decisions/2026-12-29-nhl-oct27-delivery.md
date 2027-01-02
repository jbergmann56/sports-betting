# October 27 delivery chronology and the October 29 Kelly experiment

December 29, 2026, 2:00-2:09 a.m. Central analysis. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at 4c90b70329bc035932b282ecaf6279186bb065b0. Main a49a4a255f3df1a775e8b55cc466081980d8decd. Companion [pregame enrollment](2026-12-29-nhl-prospective-watch.md).

**Pregame communication is now established for both releases.** The newly located [Gambling Model overview](https://chatgpt.com/c/6adfd6ea-a168-83ea-97ca-49b504cbeaa4) contains the original comparison summary, a subsequent package link and a separate two-model display for the revised slate. The [previous archive check](2026-12-29-nhl-oct27-authority.md) established file integrity. These messages date the communicated results. An independent bookmaker timestamp, an immutable link between the sent file and recovered bytes, and pre-quote model issuance remain unverified. Zero retrospective enrollments.

## Two sources and three price messages

All times below are UTC. The archived schedule puts the first start at 23:00 October 27. For user input use the start of the containing turn. For assistant output use its completion time, which is an upper bound on communication within that turn. Keep issuer as-of times, chat times and sportsbook clocks separate. The [timestamp and digest ledger](../reproduction/nhl-2026-12-04/oct27_message_evidence.csv) preserves both ends of each turn.

| Date and time | Evidence and scope |
|---|---|
| Oct 26 22:40:54 | The user required joint portfolio sizing that accounts for probability uncertainty without applying calibration uncertainty twice. |
| Oct 26 23:46:23 | Message 489df0a6-fbdd-50dc-88b8-a328fd0c9224 reported Day-0 and V15 on the same BetUS inputs before play. Ten games of eleven, 60 market sides, 20 totals sides, two and eight positive modeled-EV flags respectively. The mean absolute win probability difference of 4.68 percentage points matches the archived 4.677542. |
| Oct 26 23:55:46 | Message 80d2759d-aed9-5aae-962f-fb31ec329b5e linked the rollout. Verified the 35 integrity checks and both displayed Day-0 Over 6 rows against the corresponding archived game, side, line, odds, rounded win probability and historical EV. These are transcription checks only. |
| Oct 27 14:46:33 | First pasted price message had ten identifiable games. The trailing block lacks both team names. Leave it unmatched. The named set includes LAK-CHI and excludes BUF-SJS. The separate ten-game BetUS set excludes LAK-CHI. |
| Oct 27 16:19:34 | The conversation linked a prospective forecast freeze. The link does not prove the underlying file bytes. |
| Oct 27 21:10:39 | Revised user message 29955d16-dfef-4641-8487-f450368302aa names all 11 games. The assistant recorded a claimed freeze at 21:18 and reported scoring by 21:31:35. No independent book clock was established. |
| Oct 27 22:28:28 | Message 04b38503-479d-5ce8-a27b-d529aed356a4 supplied the 11-game Day-0 and V15 comparison before puck drop. Day-0 is the champion. The challenger is V15 joint score for ML and PL and conditional count for OU. |
| Oct 27 22:38:33 | A later user message changed 17 of the 33 paired contracts. This message postdates the display. Exclude its extra October 28 game. Exclude the Grand Salami entries with conflicting October 17 headers from both revised inputs. |

[All 66 comparisons](../reproduction/nhl-2026-12-04/oct27_display_crosswalk.csv) check the side shown by each model against the corresponding team or Over/Under selection, exact price and line where applicable. The two columns can select the same side. They count as two display checks, never as independent wagers. These are transcript comparisons, without grading, odds ingestion or estimation from EV.

| Market | Matched morning input | Matched 21:10 input | Same terms in later 22:38 input |
|---|---:|---:|---:|
| Moneyline | 2/20 | 22/22 | 8/22 |
| Puck line | 0/20 | 22/22 | 10/22 |
| Total | 4/20 | 22/22 | 14/22 |
| Total display comparisons | 6/60 | 66/66 | 32/66 |

The later column is a timing check only. Missing outcome and price IDs, complete bookmaker response and independently authenticated observation time still prevent use as a verified Bovada cohort. The summary does not recover a full win/push/loss distribution for each of the 11 games. No new outcomes or performance estimates.

## Adjusted Kelly evidence

The [earlier NHL betsheet thread](https://chatgpt.com/c/6ac7cf6c-09fc-83e9-a8eb-aa21009499ae), message f612731d-c93f-44c2-8279-7d4d94553b1c, dated the October 24 V15 package link and described joint calibration as pending. The [October 26 authority and October 27 archive](2026-12-29-nhl-oct27-authority.md) independently corroborate the restriction.

In Gambling Model overview, October 29 messages 83e018ea-ba67-52bd-b7f3-dd97152be816 and e96b8e04-7c8f-5eb8-ac1c-c78876a7916f point to the same experimental package. Message 46a1c943-259a-57fa-a5d2-709031658a22 linked a further execution report and explicitly withheld certification. The following are **reported claims awaiting file verification**.

- Fourteen games on October 27-28 were used to fit the exploratory posterior. Exclude those games from independent testing of that fitted version. Its October 29 predictions would require their own pregame proof.
- The report describes 2,500 simulated slates for 14 candidate contracts, a same-game score distribution and shared calibration parameters. It identifies unresolved cross-game shocks and sensitivity to the prior. No solver was executed here.
- The reported eight sign changes among ten puck-line candidates are an exploratory calibration warning. They do not demonstrate out-of-sample growth or a viable allocation. The [earlier reference implementation](2026-12-06-nhl-adjusted-kelly-method-recovery.md) cannot be assumed to be the same release.

Browser startup failed before it could open the library. The chat reader returned links without attached archive bodies. The Drive name query returned zero candidate files. Searches in Gambling, Downloads and project data also inspected 857 first-level member names across 28 readable NHL-named ZIPs. One NHL_ML_MODEL_CURRENT_AUTHORITATIVE_V3.zip was unreadable. No linked October 29 package was recovered from these checks. Keep the original approval record, posterior generator, exact release, constraints, calibration, dependence and numerical fixtures open. No authorization, sizing, log-growth, drawdown, account or application change.

## Verification

Revisited the [Gambling cleanup and progress conversations](2026-12-29-nhl-original-training-sources.md) and read Gambling Model overview, NHL Betsheet OLD2, NHL Model and NHL Bet Model Old to their terminal cursors. At ten turns per page and a 20,000-character item limit the four returned 98/93/27/24 turns and 226/175/54/42 message items respectively. Only the two already documented messages in NHL Bet Model Old contained the literal early PL composite, late OU consensus or segment_router markers. The [original v0.1 rules](2026-12-22-nhl-original-chat-rule-evidence.md), endpoint conventions and ordered dispatch remain incomplete. The unchanged replay and dependent discovery stay blocked. Negative results apply only to the text exposed.

The private message extract in Gambling/outputs/NHL_OCT27_DELIVERY_20261229T0801Z contains 15 messages keyed by the IDs in the ledger. SHA-256 976a229553309bc1046d5efc7d3f144ac0127c8e92425d4dc77e0da1a90b9512. Verify each message's UTF-8 text digest separately. No message bodies, library tokens or full quotes are included in the research outputs. The [read-only audit](../reproduction/nhl-2026-12-04/oct27_delivery.py) also requires the [original rollout inputs](2026-12-29-nhl-oct27-authority.md). The parser initially counted the opposing handicap as another row. It now consumes the full price block and has a regression test for that case. The [seven tests](../reproduction/nhl-2026-12-04/test_oct27_delivery.py) include timing, missing teams, invalid prices, both displayed model columns and publisher controls.

From docs/research/reproduction/nhl-2026-12-04 with private captures and original downloads, all three reports reproduced.

```python
from pathlib import Path
from momentum_dec29 import freeze
from oct27_delivery import run
root = Path.home()/"Documents/ChatGPT/Gambling/outputs"
files = run(Path.home()/"Downloads", root/"NHL_OCT27_DELIVERY_20261229T0801Z/messages.json")
files["momentum_dec29_pregame.csv"] = freeze(root/"NHL_WINDOW_CHECK_20261229T080107Z")
for name, body in files.items():
    assert Path(name).read_text(encoding="utf8") == body
```

LF SHA-256 for message evidence, display comparisons and the December 29 publisher ledger respectively.

```text
f1e606e5c8a25a399c3a44b4532f3d22254845dffcc421b4d474b143ee0a7c3c
d68c71b4045db14efd410e76aef01bd1217e020346aa175d46faeb7324c844c0
c48f71725e9ab27d431f25853f08c0f9d0d9a8e6d14dabffb7bb93d1e992452b
```

From the checkout, 136 reproduction tests and 34 scoped NHL research tests passed. No failures. Holdout scoring, clustering and multiplicity tests do not apply to a provenance and pregame enrollment check.

```text
python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"
python -m unittest discover -s scripts/research -p "test_nhl*.py"
```

Next check whether earlier frozen MomentumNHL captures contain the same version and forecast metadata as the December 29 edition. Preserve the original displayed probabilities in any comparison. For the experimental Kelly archive, seek the original October 29 inputs and output digests before attempting a replay.
