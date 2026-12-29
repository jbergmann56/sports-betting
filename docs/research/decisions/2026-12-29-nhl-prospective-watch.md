# December 29 NHL prospective forecast watch

## December 28, 9:23 p.m. Central

All 11 scheduled games were pregame. The first group starts at 6 p.m. Central on December 29. IDs, ordered teams and start times matched the opening ledger. The [updated native ledger](../reproduction/nhl-2026-12-04/dec29_slate_enrollment_20261229T032350Z.csv) preserves each first check. The narrowed live SQLite query matched zero of 2 NHL pipeline runs, 17 registrations and 558 scores using December 29 date keys and all 11 official event IDs. Dated local filenames, Drive and recent delivery evidence yielded no eligible original pair. Day-0 OU V1/V15 Conditional Count V6 enrollment is 0/11 for this slate and five overall. All windows remain open. No native holdout outcomes were inspected. Historical v0.1 remains blocked.

The [PuckCast moneyline ledger](../reproduction/nhl-2026-12-04/puckcast_dec29_pregame_ml.csv) freezes 11/11 forecasts from the dated page. The current page still listed the seven December 28 games. Use the dated snapshot for December 29 grading. All home and away probabilities are in (0,1) and sum to one within 1e-7. Each matched the official date, ID, teams and UTC start. All receipts precede every start. Publisher model version is unavailable. Once official finals are available, grade one home-win Brier and natural log loss per game versus the fixed 50% baseline. No performance estimate or promotion at enrollment.

Base b0a56f7. Raw responses and receipts in Gambling/outputs/NHL_WINDOW_CHECK_20261229T032350Z. To reproduce use the [December 19 extraction](2026-12-19-nhl-puckcast-nine-pregame.md) on dated.html and score.json with the December 29 date, expected count 11 and receipts.json. Next seek the first eligible native pair and independently timestamped MomentumNHL forecasts.

[score.json](https://api-web.nhle.com/v1/score/2026-12-29?check=20261229T032350Z) captured 2026-12-29T03:23:50.725509+00:00, SHA-256 6e136effb774959ee7b5e348219f2b3df46370f6e017a42e15fd535e583a502a.

[dated.html](https://puckcast.ai/predictions/2026-12-29) captured 2026-12-29T03:23:51.244072+00:00, SHA-256 33a349fef8fc91f4ac8dc9a083aa9709683998a75ffa45fa54dfd17bd5123758.

[current.html](https://puckcast.ai/predictions) captured 2026-12-29T03:23:52.242474+00:00, SHA-256 d0f275691db87dc71f11028fe5b62343fddf2c32438677f060a5e328dd102e4c.

All 11 forecast identity and probability checks and all 34 scoped NHL research tests passed.
