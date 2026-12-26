"""ESPN BPI Matchup Predictor capture -> external moneyline EV (comparison only)."""
import io
import json
import shutil
import tempfile
import unittest
import urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path

from gambling.pipeline import nba_espn_bpi as nb

FIX = Path(__file__).parent / "fixtures" / "nba_espn_bpi"
T0 = datetime(2026, 12, 26, 5, 47, 49, tzinfo=timezone.utc)     # when the real fixtures were read


class _Resp(io.BytesIO):
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _opener(overrides=None):
    """Serve the real (trimmed) 2026-12-26 responses by URL; ``overrides`` maps URL -> bytes or an exception."""
    overrides = overrides or {}

    def open_(req, timeout=None):
        url = req.full_url
        if url in overrides:
            v = overrides[url]
            if isinstance(v, Exception):
                raise v
            return _Resp(v)
        if "scoreboard" in url:
            return _Resp((FIX / "scoreboard_20261226.json").read_bytes() if "20261226" in url
                         else b'{"events": []}')
        event = url.rsplit("=", 1)[1]
        return _Resp((FIX / f"summary_{event}.json").read_bytes())
    return open_


def _clock(start=T0, step=timedelta(seconds=1)):
    t = [start]

    def now():
        t[0] += step
        return t[0]
    return now


def _capture(root, overrides=None, start=T0, dates=("2026-12-26",)):
    return nb.capture(list(dates), root, opener=_opener(overrides), clock=_clock(start))


def _row(event="E1", side="Home", odds=-150, market="Moneyline", quote="2026-12-26T06:00:00Z"):
    return {"Event ID": event, "Market": market, "Side": side, "American Odds": odds, "Quote As-Of UTC": quote,
            "EV (per 1u risked)": 0.01, "P(Win)": 0.5, "Full Kelly": 0.0, "Production Qualification": "x"}


EVENTS = {"E1": ("Portland Trail Blazers", "Washington Wizards", "2026-12-26T18:00:00Z"),
          "E2": ("Memphis Grizzlies", "Los Angeles Clippers", "2026-12-27T03:30:00Z")}
SUMMARY_WSH = nb.SUMMARY_URL.format(event="401910187")


class Capture(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)

    def test_every_response_kept_with_url_time_status_and_hash(self):
        folder = _capture(self.tmp)
        meta = json.loads((folder / nb.CAPTURE_FILE).read_text())
        self.assertEqual(len(meta["requests"]), 9)                 # scoreboard + 8 summaries
        times = [r["retrieved_utc"] for r in meta["requests"]]
        self.assertEqual(len(set(times)), 9)                       # each pull keeps its own time
        sb = meta["requests"][0]
        self.assertEqual(sb["url"], nb.SCOREBOARD_URL.format(ymd="20261226"))
        self.assertEqual((sb["http_status"], sb["error"]), (200, None))
        self.assertEqual((folder / sb["file"]).read_bytes(), (FIX / "scoreboard_20261226.json").read_bytes())

    def test_real_predictor_values_parse(self):
        cap = nb.load_capture(_capture(self.tmp))
        self.assertEqual(cap["errors"], [])
        by = {g["home"]["abbr"]: g for g in cap["games"]}
        self.assertEqual(len(by), 8)
        self.assertAlmostEqual(by["WSH"]["home_win_p"], 0.313)
        self.assertAlmostEqual(by["ATL"]["home_win_p"], 0.742)
        self.assertEqual(by["LAC"]["away"]["abbr"], "MEM")
        self.assertTrue(all(g["state"] == "pre" for g in cap["games"]))

    def test_refusal_and_network_error_are_recorded_not_raised(self):
        url = nb.SCOREBOARD_URL.format(ymd="20261226")
        err = urllib.error.HTTPError(url, 403, "Forbidden", {}, io.BytesIO(b"no"))
        cap = nb.load_capture(_capture(self.tmp, {url: err}))
        self.assertEqual(cap["games"], [])
        self.assertIn("HTTP 403", cap["errors"][0])
        cap = nb.load_capture(_capture(self.tmp, {url: urllib.error.URLError("down")}))
        self.assertIn("FETCH_FAILED", cap["errors"][0])

    def test_changed_file_is_refused(self):
        folder = _capture(self.tmp)
        (folder / "summary_401910187.json").write_bytes(b"{}")
        with self.assertRaises(ValueError):
            nb.load_capture(folder)

    def test_missing_or_swapped_predictor(self):
        body = json.loads((FIX / "summary_401910187.json").read_text())
        none = dict(body, predictor=None)
        swapped = json.loads(json.dumps(body))
        swapped["predictor"]["homeTeam"]["id"], swapped["predictor"]["awayTeam"]["id"] = "22", "27"
        for b, want in ((none, "NO_PREDICTOR"), (swapped, "PARSE_FAILED")):
            cap = nb.load_capture(_capture(self.tmp, {SUMMARY_WSH: json.dumps(b).encode()}))
            g = next(g for g in cap["games"] if g["event_id"] == "401910187")
            self.assertIsNone(g["home_win_p"])
            self.assertTrue(g["error"].startswith(want), g["error"])

    def test_latest_capture_covers_the_slate_and_finished_before_the_run(self):
        a = _capture(self.tmp, start=T0)
        b = _capture(self.tmp, start=T0 + timedelta(hours=1))
        _capture(self.tmp, start=T0 + timedelta(hours=2), dates=("2026-12-27",))
        self.assertEqual(nb.latest_capture(self.tmp, "2026-12-26", T0 + timedelta(hours=3)), b)
        self.assertEqual(nb.latest_capture(self.tmp, "2026-12-26", T0 + timedelta(minutes=30)), a)
        self.assertIsNone(nb.latest_capture(self.tmp, "2026-12-26", T0))
        self.assertIsNone(nb.latest_capture(self.tmp / "none", "2026-12-26", T0))


class Apply(unittest.TestCase):
    def setUp(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        self.cap = nb.load_capture(_capture(tmp))
        self.tmp = tmp

    def apply(self, *rows, cap=None):
        rows = list(rows)
        counts = nb.apply_capture(rows, self.cap if cap is None else cap, EVENTS)
        return rows, counts

    def test_moneyline_ev_uses_the_exact_bovada_price(self):
        (home, away), counts = self.apply(_row(odds=150), _row(side="Away", odds=-180))
        self.assertAlmostEqual(home["ESPN BPI EV"], 1.5 * 0.313 - 0.687)
        self.assertAlmostEqual(away["ESPN BPI EV"], (100 / 180) * 0.687 - 0.313)
        self.assertTrue(home["ESPN BPI Status"].startswith("SUPPLIED_UNCERTIFIED: ESPN event 401910187"))
        self.assertIn("p_win 0.313", home["ESPN BPI Status"])
        self.assertEqual(counts["valid"], 2)

    def test_board_name_matches_espn_short_name(self):
        (row,), _ = self.apply(_row(event="E2", side="Home", odds=200))   # "Los Angeles" vs ESPN "LA Clippers"
        self.assertAlmostEqual(row["ESPN BPI EV"], 2.0 * 0.282 - 0.718)

    def test_spread_and_total_have_no_conversion(self):
        rows, _ = self.apply(_row(market="Spread"), _row(market="Total"))
        self.assertTrue(all(r["ESPN BPI EV"] is None and r["ESPN BPI Status"] == nb.NO_CONVERSION for r in rows))

    def test_retrieved_after_the_quote_is_refused(self):
        (row,), _ = self.apply(_row(quote="2026-12-26T05:47:50Z"))
        self.assertIsNone(row["ESPN BPI EV"])
        self.assertTrue(row["ESPN BPI Status"].startswith("UNAVAILABLE_CHRONOLOGY"))

    def test_board_request_time_is_the_reference_when_known(self):
        # 2026-12-26 7:00 AM on the PC: Bovada CDN snapshot 13:04:17, BPI pulled 13:04:17.9-18.7, board request
        # 13:04:21.3. Against the snapshot every moneyline was refused; against the request they are in order.
        late_snapshot = _row(quote="2026-12-26T05:47:49Z")        # snapshot a moment before the BPI pull
        rows = [late_snapshot]
        nb.apply_capture(rows, self.cap, EVENTS, "2026-12-26T05:48:30+00:00")
        self.assertIsNotNone(rows[0]["ESPN BPI EV"])
        self.assertIn("board request 2026-12-26T05:48:30+00:00; Bovada snapshot 2026-12-26T05:47:49+00:00",
                      rows[0]["ESPN BPI Status"])
        rows = [_row(quote="2026-12-26T05:47:49Z")]
        nb.apply_capture(rows, self.cap, EVENTS)                   # no board time: the old, stricter reference
        self.assertTrue(rows[0]["ESPN BPI Status"].startswith("UNAVAILABLE_CHRONOLOGY"))
        rows = [_row()]
        nb.apply_capture(rows, self.cap, EVENTS, "2026-12-26T05:47:50+00:00")   # BPI still running at the request
        self.assertIn("after the Bovada board request", rows[0]["ESPN BPI Status"])
        rows = [_row()]
        nb.apply_capture(rows, self.cap, EVENTS, "2026-12-26T08:00:00+00:00")
        self.assertTrue(rows[0]["ESPN BPI Status"].startswith("UNAVAILABLE_STALE"))

    def test_board_started_reads_the_capture_manifest(self):
        d = self.tmp / "cap"
        d.mkdir()
        self.assertIsNone(nb.board_started(d))
        (d / "manifest.json").write_text(json.dumps({"started_utc": "2026-12-26T13:04:21.275271+00:00"}))
        self.assertEqual(nb.board_started(d), "2026-12-26T13:04:21.275271+00:00")

    def test_capture_more_than_two_hours_before_the_quote_is_stale(self):
        (row,), _ = self.apply(_row(quote="2026-12-26T08:00:00Z"))
        self.assertTrue(row["ESPN BPI Status"].startswith("UNAVAILABLE_STALE"))

    def test_post_tip_value_is_never_used(self):
        late = nb.load_capture(_capture(self.tmp, start=datetime(2026, 12, 26, 18, 0, tzinfo=timezone.utc)))
        (row,), _ = self.apply(_row(quote="2026-12-26T18:30:00Z"), cap=late)
        self.assertTrue(row["ESPN BPI Status"].startswith("UNAVAILABLE_NOT_PREGAME"))
        body = json.loads((FIX / "summary_401910187.json").read_text())
        body["header"]["competitions"][0]["status"]["type"]["state"] = "in"
        live = nb.load_capture(_capture(self.tmp, {SUMMARY_WSH: json.dumps(body).encode()}))
        (row,), _ = self.apply(_row(), cap=live)
        self.assertTrue(row["ESPN BPI Status"].startswith("UNAVAILABLE_NOT_PREGAME"))

    def test_no_capture_unreadable_capture_and_unmatched_game(self):
        rows = [_row()]
        nb.apply_capture(rows, None, EVENTS)
        self.assertEqual(rows[0]["ESPN BPI Status"], nb.NOT_CAPTURED)
        (row,), _ = self.apply(_row(), cap=dict(folder="f", games=[], error="UNREADABLE: x"))
        self.assertTrue(row["ESPN BPI Status"].startswith("UNAVAILABLE: ESPN BPI capture UNREADABLE"))
        rows = [_row(event="E9")]
        nb.apply_capture(rows, self.cap, dict(EVENTS, E9=("Boston Celtics", "Miami Heat", None)))
        self.assertIn("not found once", rows[0]["ESPN BPI Status"])
        rows = [_row(event="E8")]
        nb.apply_capture(rows, self.cap, EVENTS)
        self.assertIn("identity not available", rows[0]["ESPN BPI Status"])

    def test_bpi_never_changes_model_fields(self):
        row = _row(odds=150)
        before = dict(row)
        self.apply(row)
        changed = {k for k in row if before.get(k) != row[k]}
        self.assertEqual(changed, {"ESPN BPI EV", "ESPN BPI Status"})


class SheetHandOff(unittest.TestCase):
    def test_bpi_columns_reach_the_v1_contract(self):
        from gambling.betsheets import contract as c
        from gambling.pipeline import nba_fullmarket as fm
        self.assertEqual(c.OPTIONAL_RUNTIME_COLUMN_MAP["ESPN BPI EV"], ("ext", "nba_espn_bpi_ev"))
        self.assertEqual(list(c.OPTIONAL_RUNTIME_COLUMN_MAP), fm.OPTIONAL)
        for _kind, dest in c.OPTIONAL_RUNTIME_COLUMN_MAP.values():
            self.assertIn(dest, c.NBA_EXTENSION_COLUMNS)
        self.assertFalse(set(fm.OPTIONAL) & set(fm.ORDER))     # archived golden runs keep their 66 columns
        self.assertEqual(fm.delivery_columns([{"x": 1}]), fm.ORDER)
        self.assertEqual(fm.delivery_columns([{"ESPN BPI EV": None, "ESPN BPI Status": "s"}])[-2:], fm.OPTIONAL)
        self.assertEqual(fm.BPI_STATUS, nb.NOT_CAPTURED)
        self.assertFalse(fm.BPI_STATUS.startswith(c._DEFAULT_BASELINE_STATUS))   # the specific reason is kept


class Morning(unittest.TestCase):
    def test_bpi_is_captured_before_the_board(self):
        import datetime as dt
        from types import SimpleNamespace
        from unittest import mock
        from gambling import cli
        calls = []
        with mock.patch.object(cli, "main", lambda argv, paths: calls.append(argv[0]) or 0), \
                mock.patch.object(cli, "_refresh_lookback", lambda p: 0), \
                mock.patch.object(cli, "_refresh_links", lambda p: 0), \
                mock.patch.object(cli, "_capture_espn_bpi", lambda p, today: calls.append("espn_bpi") or 0), \
                mock.patch.object(cli, "_central_today", lambda: dt.date(2026, 12, 26)):
            cli.cmd_morning(SimpleNamespace(sport=["NBA"], date=None, lookback=1, no_record=False, board=None,
                                            as_of=None), SimpleNamespace(captures="captures"))
        self.assertLess(calls.index("espn_bpi"), calls.index("fetch"))

    def test_capture_failure_never_stops_the_morning(self):
        from types import SimpleNamespace
        from unittest import mock
        import datetime as dt
        from gambling import cli
        with mock.patch.object(nb, "capture", side_effect=OSError("disk")):
            self.assertEqual(cli._capture_espn_bpi(SimpleNamespace(captures=Path("x")), dt.date(2026, 12, 26)),
                             cli.EXIT_OK)



def _synthetic_capture(root, start=datetime(2026, 11, 28, 15, 0, tzinfo=timezone.utc)):
    """A SYNTHETIC test capture (invented 40% home value) for the 2026-11-28 fixture game ORL @ WSH."""
    sb = {"events": [{"id": "999", "date": "2026-11-28T22:00Z", "name": "Orlando Magic at Washington Wizards",
                      "status": {"type": {"state": "pre"}}, "competitions": [{"competitors": [
                          {"id": "27", "homeAway": "home", "team": {"id": "27", "abbreviation": "WSH",
                                                                     "displayName": "Washington Wizards", "name": "Wizards"}},
                          {"id": "19", "homeAway": "away", "team": {"id": "19", "abbreviation": "ORL",
                                                                     "displayName": "Orlando Magic", "name": "Magic"}}]}]}]}
    summ = {"header": {"id": "999", "competitions": [dict(sb["events"][0]["competitions"][0], date="2026-11-28T22:00Z",
                                                          status={"type": {"state": "pre"}})]},
            "predictor": {"header": "Matchup Predictor", "homeTeam": {"id": "27", "gameProjection": "40.0"},
                          "awayTeam": {"id": "19", "gameProjection": "60.0"}}}
    over = {nb.SCOREBOARD_URL.format(ymd="20261128"): json.dumps(sb).encode(),
            nb.SUMMARY_URL.format(event="999"): json.dumps(summ).encode()}
    return nb.capture(["2026-11-28"], root, opener=_opener(over),
                      clock=_clock(start))


class DailyRun(unittest.TestCase):
    def test_bpi_reaches_fullmarket_v1_manifest_and_seal(self):
        from tests.test_nba_adapter import MODEL_ENV, registry_authority
        if not MODEL_ENV:
            self.skipTest("model environment not installed (requirements-models.txt)")
        from gambling.pipeline import run_archive
        from gambling.pipeline.nba import run_nba_daily
        from tests.test_nba_n6 import CAPTURE, HISTORY, NOW, read
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _synthetic_capture(root / "captures")
            m = run_nba_daily("2026-11-28", CAPTURE, root, None, base_history=HISTORY, authority=registry_authority(),
                              now=NOW, espn_bpi_root=root / "captures")
            run = Path(m["run_dir"])
            ext = m["inputs"]["external_baselines"]["espn_bpi"]
            self.assertEqual(ext["rows_with_bpi_ev"], ext["by_reason"]["VALID"])
            self.assertGreaterEqual(ext["rows_with_bpi_ev"], 2)
            rows = read(run / "betsheet_v1.csv")
            ml = [r for r in rows if r["event_id"] == "33964625" and r["market"] == "Moneyline"]
            self.assertTrue(ml)
            for r in ml:
                p = 0.4 if r["side"] == "Home" else 0.6
                o = float(r["american_odds"])
                self.assertAlmostEqual(float(r["nba_espn_bpi_ev"]), (o / 100 if o > 0 else 100 / -o) * p - (1 - p))
            other = [r for r in rows if r["event_id"] != "33964625"]
            self.assertTrue(other and all(r["nba_espn_bpi_ev"] in ("", None) and r["nba_espn_bpi_status"] for r in other))
            self.assertTrue((run / "inputs" / "espn_bpi" / nb.CAPTURE_FILE).is_file())
            self.assertEqual(run_archive.verify(run)["status"], "INTACT")

    def test_board_request_time_from_the_capture_manifest(self):
        """BPI pulled after the Bovada CDN snapshot (15:39:29) but before our board request (15:45) is in order."""
        from tests.test_nba_adapter import MODEL_ENV, registry_authority
        if not MODEL_ENV:
            self.skipTest("model environment not installed (requirements-models.txt)")
        from gambling.pipeline.nba import run_nba_daily
        from tests.test_nba_n6 import CAPTURE, HISTORY, NOW, read
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            board = root / "board"
            board.mkdir()
            shutil.copy(CAPTURE, board / "quotes.csv")
            (board / "manifest.json").write_text(json.dumps({"started_utc": "2026-11-28T15:45:00+00:00"}))
            _synthetic_capture(root / "captures", start=datetime(2026, 11, 28, 15, 40, tzinfo=timezone.utc))
            m = run_nba_daily("2026-11-28", board / "quotes.csv", root, None, base_history=HISTORY,
                              authority=registry_authority(), now=NOW, espn_bpi_root=root / "captures")
            ext = m["inputs"]["external_baselines"]["espn_bpi"]
            self.assertEqual(ext["chronology_reference"]["board_request_started_utc"], "2026-11-28T15:45:00+00:00")
            self.assertGreaterEqual(ext["rows_with_bpi_ev"], 2)
            self.assertNotIn("UNAVAILABLE_CHRONOLOGY", ext["by_reason"])
            rows = [r for r in read(Path(m["run_dir"]) / "betsheet_v1.csv")
                    if r["event_id"] == "33964625" and r["market"] == "Moneyline"]
            self.assertTrue(rows and all("board request 2026-11-28T15:45:00+00:00" in r["nba_espn_bpi_status"]
                                         for r in rows))

    def test_no_capture_leaves_a_reason_and_no_manifest_entry(self):
        from tests.test_nba_adapter import MODEL_ENV, registry_authority
        if not MODEL_ENV:
            self.skipTest("model environment not installed (requirements-models.txt)")
        from gambling.pipeline.nba import run_nba_daily
        from tests.test_nba_n6 import CAPTURE, HISTORY, NOW, read
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            m = run_nba_daily("2026-11-28", CAPTURE, root, None, base_history=HISTORY, authority=registry_authority(),
                              now=NOW, espn_bpi_root=root / "captures")
            self.assertNotIn("espn_bpi", m["inputs"]["external_baselines"] or {})
            rows = read(Path(m["run_dir"]) / "betsheet_v1.csv")
            want = {r["market"]: (nb.NOT_CAPTURED if r["market"] == "Moneyline" else nb.NO_CONVERSION) for r in rows}
            self.assertTrue(rows and all(r["nba_espn_bpi_status"] == want[r["market"]] for r in rows))
            fm_head = (Path(m["run_dir"]) / "fullmarket.csv").read_text(encoding="utf-8").splitlines()[0]
            self.assertIn("ESPN BPI Status", fm_head)

    def test_a_run_that_does_not_look_for_bpi_keeps_the_archived_columns(self):
        from tests.test_nba_adapter import MODEL_ENV, registry_authority
        if not MODEL_ENV:
            self.skipTest("model environment not installed (requirements-models.txt)")
        from gambling.pipeline.nba import run_nba_daily
        from tests.test_nba_n6 import CAPTURE, HISTORY, NOW, read
        with tempfile.TemporaryDirectory() as d:
            m = run_nba_daily("2026-11-28", CAPTURE, Path(d), None, base_history=HISTORY,
                              authority=registry_authority(), now=NOW)
            fm_head = (Path(m["run_dir"]) / "fullmarket.csv").read_text(encoding="utf-8").splitlines()[0]
            self.assertNotIn("ESPN BPI", fm_head)
            rows = read(Path(m["run_dir"]) / "betsheet_v1.csv")
            self.assertTrue(all(r["nba_espn_bpi_ev"] in ("", None) for r in rows))


if __name__ == "__main__":
    unittest.main()
