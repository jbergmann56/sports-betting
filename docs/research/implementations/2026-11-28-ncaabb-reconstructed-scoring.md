# November 28 NCAABB reconstructed scoring — research handoff

Status: research only; no promotion or production authorization. Quote timestamps unverified. Use existing `gambling/modeldata` import pipeline and local SQLite; do not commit runtime DB or personal account data. This document records source inventory, not completed import.

## Research run

58 named games matched; one anonymous quote block retained unscored. V4: 174 market predictions; V5: 340 priced side opportunities. Workbook: 708 internal contract rows, 44 positive-EV rows upcoming at the historical capture, 91 rows joined to archived paper segment evidence. T-Rank: November 26 forecast snapshot, 58 matched games, 108 priced ML contracts; no spread/total baseline probability certification. Actual P&L unavailable. V5 adjusted Kelly unavailable. No historical score or model parameter changed.

V4 isolated adapter empty-subset correction and research price availability gate reproduced November 26 fixture: 21 games, 63 market predictions, 3,780 compared cells, zero differences (research workspace report; not repo CI). Preserve original legacy bytes. V4 adjusted Kelly zero for unverified timing. V5 refund EV uses V4 push estimate, separately from original conditional EV. Do not publish reconstructed quotes as verified pregame observations.

## Source inventory (research workspace, not yet transferred)

SHA-256 of original local files:

| File | SHA-256 |
|---|---|
| Pasted markdown.md (Nov 26 final ESPN) | b9046499337837b4e5c22176eb56c660fc2a6f8f1a64dd6d6b3b3ef34b05210e |
| Pasted text(1).txt (Nov 27 ESPN) | 67d3f7ba9dd9c07a768e952cebad07198e368d3d6be043815ff3515a712c9d25 |
| Pasted text (2).txt (Nov 28 ESPN) | fa7537bd44e7e6f2ec309c0d12bab31f6a78a2f560cecb1ef062342a2fedad8f |
| run28/quotes.txt (transcription) | 86e9044928186be92de6298baca1a4f13106c358f349a0e1d380062afada78d8 |
| run28/inputs.csv | a442e94eb12b7997ee045fb1e3553f411472125fee8a71cb4b17654fbeac0328 |
| run28/research_v4.csv | 2782a734d1816ddda58641d0b82614330e0fbc5fc63bcf901f1c51ad42ebaabb |
| run28/research_v5_opportunities.csv | a0ce8446b0770f1bd83ecad75d2689bda0808cc6219a511e139df460641e722d |
| run28/research_v5_predictions.csv | aeb91e6a68e6605f74e1181e0faa1e005024d11484d4e399e7e30a49b3620bf2 |
| run28/parity26.csv | 6a2fe065223226f245e47eb533bfacf3dd0a81676b0b47b5e23f7acb54145f1d |
| run28/trank_baseline.csv | 63436bbdd0d57fb27c43b5a8a7912db795508c027aec51b5aa45f65edc44e7b0 |

## Transfer procedure

Use the existing modeldata CLI on a verified database copy. Import as STAGED, preserve original bytes and actual availability times, verify each source hash and parsed row hashes, reconcile duplicates/conflicts and missing dependencies; register research runs only against existing release IDs. Do not append reconstructed quotes to the published master without review. Keep account data separate. Run full repository tests and frozen golden replay before integration. No local database import or repo CI has been executed by this handoff.
