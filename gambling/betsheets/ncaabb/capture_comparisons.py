"""Optional, verified, research-only comparison inputs for a captured NCAABB daily board.

Scope: the capture route only (``python -m gambling daily NCAABB --ncaabb-comparisons FILE
--ncaabb-comparisons-sha256 HEX``). Without those flags nothing here runs and the board, V4
champion, cash windows, authority and permissions are exactly as before. Nothing here scores,
re-tiers, authorizes or changes a V4 row; it only attaches labelled *research* fields to rows
that already exist, using row fields the shared publisher already displays:

* ``v5_shadow_*``  -- precomputed output of the frozen ``NCAABB_V5_PROSPECTIVE_SHADOW`` scorer
  (``gambling.models.ncaabb.v5_shadow``). The bundle carries the scorer's own probability/tier
  (and optional ``shadow_ev``/``shadow_full_kelly``); this module never derives V5 EV or Kelly.
* ``external_ev`` / ``trank_*`` -- T-Rank as a **separate moneyline-only external benchmark**,
  never a model release. ``external_ev`` is the plain no-push moneyline expectation per unit
  staked, ``p * (decimal_odds - 1) - (1 - p)``, at the captured Bovada price.

Fail closed: anything unverifiable raises :class:`ComparisonError` and the run is blocked; no
record is silently dropped, repaired or rescored. A row with no matching record stays visibly
``UNAVAILABLE`` (never PASS, never 0.5).

Evidence bundle (one UTF-8 JSON file, strict: unknown keys, duplicate keys, NaN are rejected).
The operator pins its SHA256 on the command line, so the bytes read are the bytes approved::

    {
      "schema": "ncaabb_capture_comparisons/1",
      "slate_date": "2026-12-23",
      "capture_quotes_sha256": "<sha256 of the capture quotes.csv given to `daily --capture`>",
      "v5_shadow": {                                   # optional section
        "release_id": "NCAABB_V5_PROSPECTIVE_SHADOW",
        "model_sha256": "<64 hex: frozen scorer/model identity>",
        "snapshot_id": "<scorer cohort id>",
        "records": [{
          "quote_id": "BOVADA:E1_Spread_Away", "event_id": "E1", "market": "Spread", "side": "Away",
          "line": -3.0, "american_odds": -110, "start_time_utc": "2026-12-23T23:00:00+00:00",
          "quote_as_of_utc": "2026-12-23T21:49:54+00:00",
          "data_cutoff_utc": "2026-12-23T21:30:00+00:00",   # <= quote_as_of_utc < start_time_utc
          "probability": 0.55, "tier": "Lean",              # tier: Lean | Pass (V5 original tier)
          "ev": 0.04, "full_kelly": 0.03                    # optional, passthrough from the scorer
        }]
      },
      "trank": {                                       # optional section, Moneyline only
        "source_name": "T-Rank", "source_url": "https://...", "source_sha256": "<64 hex of raw page>",
        "retrieved_utc": "2026-12-23T21:40:00+00:00",   # <= quote_as_of_utc of every record
        "records": [{
          "quote_id": "BOVADA:E1_Moneyline_Away", "event_id": "E1", "market": "Moneyline",
          "side": "Away", "line": null, "american_odds": -150,
          "start_time_utc": "2026-12-23T23:00:00+00:00",
          "quote_as_of_utc": "2026-12-23T21:49:54+00:00",
          "forecast_as_of_utc": "2026-12-23T21:30:00+00:00",  # <= retrieved_utc
          "probability": 0.58                                # P(this side wins), 0 <= p <= 1
        }]
      }
    }

Required external-evidence pins (the operator-approved bundle supplies the provenance; no extra
bundle keys exist for them, they are checked against these constants):

* ``v5_shadow.model_sha256`` must equal the frozen V5 parameters digest
  ``59e68d1af7a74378dcda6a132ca7362d1119e6373a5352993ff1c01b2f16d7e2``
  (``overlay/run28/v5/NCAABB_V5_FREEZE_PARAMETERS.json`` in
  ``gambling/betsheets/ncaabb_operational/phase4_pins.json``). Any other 64-hex value is rejected.
* ``trank.source_url`` must be an ``https://`` URL whose host is exactly ``barttorvik.com`` or a
  subdomain of it (e.g. ``https://barttorvik.com/trank.php``). Plain http, other schemes, look-alike
  hosts (``barttorvik.com.evil.example``, ``notbarttorvik.com``), user-info, a non-443 port,
  backslashes and whitespace are rejected.

Every record must match one captured row exactly (quote_id, event, market, side, line, price,
start and quote time). A record with no row, a row that is not an offered quote, a null/blank
id, a duplicate record, an existing ``external_ev`` on a row, a malformed or offset-less
timestamp, a T-Rank pair whose two sides do not sum to 1 (+/-1e-6), a bad probability, a
non-pregame time or a hash/slate/linkage mismatch blocks the run. This is research display
only: no wager authorization, no change to frozen original tiers or V4 authority.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional
from urllib.parse import urlsplit

from gambling.models.ncaabb.v5_shadow import RELEASE as V5_RELEASE

SCHEMA = "ncaabb_capture_comparisons/1"
TRANK_NAME = "T-Rank"
# overlay/run28/v5/NCAABB_V5_FREEZE_PARAMETERS.json in ncaabb_operational/phase4_pins.json
V5_FROZEN_PARAMETERS_SHA256 = "59e68d1af7a74378dcda6a132ca7362d1119e6373a5352993ff1c01b2f16d7e2"
TRANK_HOST = "barttorvik.com"
PAIR_TOLERANCE = 1e-6
_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_IDENTITY = ("quote_id", "event_id", "market", "side", "line", "american_odds", "start_time_utc", "quote_as_of_utc")
_TOP_KEYS = {"schema", "slate_date", "capture_quotes_sha256", "v5_shadow", "trank"}
_V5_KEYS = {"release_id", "model_sha256", "snapshot_id", "records"}
_V5_REC = set(_IDENTITY) | {"data_cutoff_utc", "probability", "tier", "ev", "full_kelly"}
_V5_REQ = set(_IDENTITY) | {"data_cutoff_utc", "probability", "tier"}
_TR_KEYS = {"source_name", "source_url", "source_sha256", "retrieved_utc", "records"}
_TR_REC = set(_IDENTITY) | {"forecast_as_of_utc", "probability"}


class ComparisonError(ValueError):
    """Unverifiable comparison input; the daily run must be blocked, never repaired."""


@dataclass(frozen=True)
class Bundle:
    data: dict
    sha256: str
    path: str


# ------------------------------------------------------------------------------------------ parsing helpers
def _no_dupes(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ComparisonError(f"duplicate JSON key {k!r}")
        out[k] = v
    return out


def _bad_constant(name):
    raise ComparisonError(f"non-finite JSON number {name}")


def _num(v: Any, what: str, allow_none: bool = False) -> Optional[float]:
    if v is None or (isinstance(v, str) and not v.strip()):
        if allow_none:
            return None
        raise ComparisonError(f"{what} is missing")
    if isinstance(v, bool):
        raise ComparisonError(f"{what} is not a number")
    try:
        x = float(v)
    except (TypeError, ValueError):
        raise ComparisonError(f"{what} is not a number: {v!r}") from None
    if not math.isfinite(x):
        raise ComparisonError(f"{what} is not finite")
    return x


def _prob(v: Any, what: str) -> float:
    x = _num(v, what)
    if not 0.0 <= x <= 1.0:
        raise ComparisonError(f"{what} outside [0, 1]: {x}")
    return x


def _utc(v: Any, what: str) -> datetime:
    if isinstance(v, datetime):
        t = v
    else:
        if not isinstance(v, str) or not v or v != v.strip():
            raise ComparisonError(f"{what} is not an ISO-8601 timestamp: {v!r}")
        try:
            t = datetime.fromisoformat(v.replace("Z", "+00:00"))
        except ValueError:
            raise ComparisonError(f"{what} is not an ISO-8601 timestamp: {v!r}") from None
    if t.tzinfo is None:
        raise ComparisonError(f"{what} has no UTC offset: {v!r}")
    return t.astimezone(timezone.utc)


def _hex(v: Any, what: str) -> str:
    t = str(v or "").strip().lower()
    if not _HEX64.match(t):
        raise ComparisonError(f"{what} must be a 64-character SHA256 hex digest")
    return t


def _ident(v: Any, what: str) -> str:
    """A non-null, non-blank string identifier (never ``str(None)``)."""
    if not isinstance(v, str) or not v.strip():
        raise ComparisonError(f"{what} must be a non-empty string, got {v!r}")
    return v.strip()


def _trank_url(v: Any) -> str:
    """HTTPS barttorvik.com (or a subdomain) only; no look-alike hosts, user-info, odd ports."""
    if not isinstance(v, str) or not v or any(c.isspace() or c == "\\" or ord(c) < 32 or ord(c) > 126 for c in v):
        raise ComparisonError(f"trank.source_url is not a plain ASCII URL: {v!r}")
    try:
        parts = urlsplit(v)
        host, port = parts.hostname, parts.port
    except ValueError:
        raise ComparisonError(f"trank.source_url is malformed: {v!r}") from None
    if parts.scheme != "https" or not v.startswith("https://"):
        raise ComparisonError(f"trank.source_url must use https: {v!r}")
    if parts.username is not None or parts.password is not None or port not in (None, 443):
        raise ComparisonError(f"trank.source_url must not carry user-info or a non-default port: {v!r}")
    if host is None or not (host == TRANK_HOST or host.endswith("." + TRANK_HOST)):
        raise ComparisonError(f"trank.source_url host must be {TRANK_HOST} or a subdomain: {v!r}")
    if any(not label for label in host.split(".")):
        raise ComparisonError(f"trank.source_url host is malformed: {v!r}")
    return v


def _keys(obj: Any, allowed: set, required: set, what: str) -> None:
    if not isinstance(obj, dict):
        raise ComparisonError(f"{what} must be an object")
    unknown, missing = sorted(set(obj) - allowed), sorted(required - set(obj))
    if unknown:
        raise ComparisonError(f"{what} has unknown keys {unknown}")
    if missing:
        raise ComparisonError(f"{what} is missing keys {missing}")


# ----------------------------------------------------------------------------------------------- the bundle
def load_bundle(path: Path, pinned_sha256: str, capture_quotes_sha256: str, slate: str) -> Bundle:
    """Read ``path`` once, require its SHA256 to equal the operator-pinned digest, then validate the
    schema, slate date and linkage to the captured quotes file (``capture_quotes_sha256``)."""
    pinned = _hex(pinned_sha256, "--ncaabb-comparisons-sha256")
    try:
        raw = Path(path).read_bytes()
    except OSError as exc:
        raise ComparisonError(f"comparison bundle unreadable: {exc}") from exc
    actual = hashlib.sha256(raw).hexdigest()
    if actual != pinned:
        raise ComparisonError(f"comparison bundle sha256 {actual} does not match the operator-pinned {pinned}")
    try:
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=_no_dupes, parse_constant=_bad_constant)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ComparisonError(f"comparison bundle is not valid JSON: {exc}") from exc
    _keys(data, _TOP_KEYS, {"schema", "slate_date", "capture_quotes_sha256"}, "bundle")
    if data["schema"] != SCHEMA:
        raise ComparisonError(f"bundle schema must be {SCHEMA!r}, got {data['schema']!r}")
    if data["slate_date"] != slate:
        raise ComparisonError(f"bundle slate_date {data['slate_date']!r} != run slate {slate!r}")
    if _hex(data["capture_quotes_sha256"], "capture_quotes_sha256") != _hex(capture_quotes_sha256, "capture hash"):
        raise ComparisonError("bundle capture_quotes_sha256 does not match the captured quotes file used for this run")
    if "v5_shadow" not in data and "trank" not in data:
        raise ComparisonError("bundle has neither a v5_shadow nor a trank section")
    return Bundle(data, actual, str(path))


def _same_float(a: Optional[float], b: Optional[float]) -> bool:
    return a is None and b is None or (a is not None and b is not None and a == b)


def _require_offered(row: dict, where: str) -> None:
    """Comparisons attach only to captured rows that are actual offered pregame quotes."""
    qstatus = str(row.get("quote_status") or "").strip().upper()
    if qstatus != "OFFERED_PREGAME":
        raise ComparisonError(f"{where}: captured row is not an offered quote (quote_status {row.get('quote_status')!r})")
    if str(row.get("status") or "").strip().upper().replace("_", " ") in ("QUOTE NOT OFFERED", "NOT OFFERED"):
        raise ComparisonError(f"{where}: captured row is not an offered quote (status {row.get('status')!r})")
    if row.get("american_odds") is None or (isinstance(row["american_odds"], str) and not row["american_odds"].strip()):
        raise ComparisonError(f"{where}: captured row has no offered price")


def _check_identity(rec: dict, row: dict, where: str) -> tuple:
    """Exact match of one record to its captured row; returns (quote time, start time)."""
    _require_offered(row, where)
    for k in ("event_id", "market", "side"):
        if _ident(rec[k], f"{where} {k}") != _ident(row.get(k), f"{where} captured {k}"):
            raise ComparisonError(f"{where}: {k} {rec[k]!r} != captured {row.get(k)!r}")
    if not _same_float(_num(rec["line"], f"{where} line", True), _num(row.get("line"), f"{where} captured line", True)):
        raise ComparisonError(f"{where}: line {rec['line']!r} != captured {row.get('line')!r}")
    price = _num(rec["american_odds"], f"{where} american_odds")
    if price != _num(row.get("american_odds"), f"{where} captured american_odds", True):
        raise ComparisonError(f"{where}: price {rec['american_odds']!r} != captured {row.get('american_odds')!r}")
    quote, start = _utc(rec["quote_as_of_utc"], f"{where} quote_as_of_utc"), _utc(rec["start_time_utc"], f"{where} start_time_utc")
    if quote != _utc(row.get("quote_as_of_utc"), f"{where} captured quote_as_of_utc"):
        raise ComparisonError(f"{where}: quote_as_of_utc differs from the captured quote time")
    if start != _utc(row.get("start_time_utc"), f"{where} captured start_time_utc"):
        raise ComparisonError(f"{where}: start_time_utc differs from the captured start time")
    if quote >= start:
        raise ComparisonError(f"{where}: quote is not pregame (quote_as_of_utc >= start_time_utc)")
    return quote, start


def _decimal(american: float) -> float:
    if american == 0 or abs(american) < 100:
        raise ComparisonError(f"invalid American price {american}")
    return 1 + (american / 100 if american > 0 else 100 / -american)


def _index_rows(rows: list[dict]) -> dict:
    by_quote: dict[str, list[dict]] = {}
    for r in rows:
        if str(r.get("quote_id") or "").strip():
            by_quote.setdefault(str(r["quote_id"]).strip(), []).append(r)
    return by_quote


def _records(section: dict, allowed: set, required: set, name: str, by_quote: dict) -> list[tuple]:
    recs = section["records"]
    if not isinstance(recs, list):
        raise ComparisonError(f"{name}.records must be a list")
    seen, out = set(), []
    for i, rec in enumerate(recs):
        where = f"{name}.records[{i}]"
        _keys(rec, allowed, required, where)
        qid = _ident(rec["quote_id"], f"{where} quote_id")
        _ident(rec["event_id"], f"{where} event_id")
        if qid in seen:
            raise ComparisonError(f"{where}: duplicate record for quote {qid!r}")
        seen.add(qid)
        matches = by_quote.get(qid)
        if not matches:
            raise ComparisonError(f"{where}: quote {qid!r} is not on the captured board")
        quote, _ = _check_identity(rec, matches[0], where)
        for other in matches[1:]:
            _check_identity(rec, other, where)
        out.append((where, rec, matches, quote))
    return out


def _build_v5(section: dict, by_quote: dict) -> tuple[dict, dict]:
    _keys(section, _V5_KEYS, _V5_KEYS, "v5_shadow")
    if section["release_id"] != V5_RELEASE:
        raise ComparisonError(f"v5_shadow.release_id must be {V5_RELEASE!r}, got {section['release_id']!r}")
    model = _hex(section["model_sha256"], "v5_shadow.model_sha256")
    if model != V5_FROZEN_PARAMETERS_SHA256:
        raise ComparisonError(
            f"v5_shadow.model_sha256 {model} is not the frozen V5 parameters digest {V5_FROZEN_PARAMETERS_SHA256}")
    _ident(section["snapshot_id"], "v5_shadow.snapshot_id")
    updates = {}
    for where, rec, matches, quote in _records(section, _V5_REC, _V5_REQ, "v5_shadow", by_quote):
        if _utc(rec["data_cutoff_utc"], f"{where} data_cutoff_utc") > quote:
            raise ComparisonError(f"{where}: data_cutoff_utc is later than the captured quote time")
        if rec["tier"] not in ("Lean", "Pass"):
            raise ComparisonError(f"{where}: unknown V5 original tier {rec['tier']!r}")
        fields = {"v5_shadow_status": "AVAILABLE_RESEARCH_ONLY", "v5_shadow_release": V5_RELEASE,
                  "v5_shadow_model_sha256": model, "v5_shadow_snapshot_id": str(section["snapshot_id"]),
                  "v5_shadow_data_cutoff_utc": str(rec["data_cutoff_utc"]),
                  "v5_shadow_probability": _prob(rec["probability"], f"{where} probability"),
                  "v5_shadow_tier": rec["tier"]}
        for src, dst in (("ev", "v5_shadow_ev"), ("full_kelly", "v5_shadow_full_kelly")):
            if rec.get(src) is not None:
                fields[dst] = _num(rec[src], f"{where} {src}")
        updates[str(rec["quote_id"]).strip()] = fields
    return updates, {"release_id": V5_RELEASE, "model_sha256": model, "snapshot_id": str(section["snapshot_id"]),
                     "records": len(updates)}


def _build_trank(section: dict, by_quote: dict) -> tuple[dict, dict]:
    _keys(section, _TR_KEYS, _TR_KEYS, "trank")
    if section["source_name"] != TRANK_NAME:
        raise ComparisonError(f"trank.source_name must be {TRANK_NAME!r}")
    _trank_url(section["source_url"])
    source_sha = _hex(section["source_sha256"], "trank.source_sha256")
    retrieved = _utc(section["retrieved_utc"], "trank.retrieved_utc")
    updates, by_event = {}, {}
    for where, rec, matches, quote in _records(section, _TR_REC, _TR_REC, "trank", by_quote):
        if rec["market"] != "Moneyline":
            raise ComparisonError(f"{where}: T-Rank is a moneyline-only benchmark, got {rec['market']!r}")
        if retrieved > quote:
            raise ComparisonError(f"{where}: trank.retrieved_utc is later than the captured quote time")
        forecast = _utc(rec["forecast_as_of_utc"], f"{where} forecast_as_of_utc")
        if forecast > retrieved:
            raise ComparisonError(f"{where}: forecast_as_of_utc is later than trank.retrieved_utc")
        p = _prob(rec["probability"], f"{where} probability")
        dec = _decimal(float(_num(rec["american_odds"], f"{where} american_odds")))
        if any(str(m.get("external_ev") or "").strip() for m in matches):
            raise ComparisonError(f"{where}: captured row already carries external_ev")
        by_event.setdefault(str(rec["event_id"]), []).append((rec["side"], p))
        updates[str(rec["quote_id"]).strip()] = {
            "external_ev": p * (dec - 1) - (1 - p), "trank_probability": p,
            "trank_forecast_as_of_utc": str(rec["forecast_as_of_utc"]),
            "trank_forecast_status": "AVAILABLE_RESEARCH_BENCHMARK"}
    for event, sides in by_event.items():
        if len(sides) == 2 and sides[0][0] != sides[1][0] and abs(sides[0][1] + sides[1][1] - 1) > PAIR_TOLERANCE:
            raise ComparisonError(f"trank: event {event!r} side probabilities do not sum to 1")
        if len(sides) > 2 or (len(sides) == 2 and sides[0][0] == sides[1][0]):
            raise ComparisonError(f"trank: event {event!r} has conflicting side records")
    return updates, {"source_name": TRANK_NAME, "source_url": section["source_url"], "source_sha256": source_sha,
                     "retrieved_utc": str(section["retrieved_utc"]), "records": len(updates)}


def apply_comparisons(rows: list[dict], bundle: Bundle) -> dict:
    """Validate every record against ``rows`` first, then attach the research fields in place.

    All-or-nothing: on :class:`ComparisonError` no row has been touched. Rows without a record keep
    explicit ``UNAVAILABLE`` statuses for the sections the bundle supplied (T-Rank only on moneyline
    rows, and ``external_ev`` stays absent). Returns the manifest provenance block.
    """
    by_quote = _index_rows(rows)
    plans, summary = [], {"bundle_path": bundle.path, "bundle_sha256": bundle.sha256, "schema": SCHEMA,
                          "capture_quotes_sha256": bundle.data["capture_quotes_sha256"], "research_only": True,
                          "authorization": "none: display-only research comparison; V4 rows unchanged"}
    for key, build, missing in (
            ("v5_shadow", _build_v5, {"v5_shadow_status": "UNAVAILABLE"}),
            ("trank", _build_trank, {"trank_forecast_status": "UNAVAILABLE"})):
        if key not in bundle.data:
            continue
        updates, info = build(bundle.data[key], by_quote)
        plans.append((updates, missing, key == "trank"))
        summary[key] = info
    for updates, missing, moneyline_only in plans:
        for r in rows:
            qid = str(r.get("quote_id") or "").strip()
            if qid in updates:
                r.update(updates[qid])
            elif not moneyline_only or r.get("market") == "Moneyline":
                r.update(missing)
            else:
                continue
            r["comparison_bundle_sha256"] = bundle.sha256
    for key in ("v5_shadow", "trank"):
        if key in summary:
            summary[key]["rows_unavailable"] = sum(
                1 for r in rows if (r.get("v5_shadow_status") if key == "v5_shadow" else r.get("trank_forecast_status"))
                == "UNAVAILABLE")
    return summary
