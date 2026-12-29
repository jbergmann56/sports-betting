import { createHash } from "node:crypto";

const FROZEN_GOALS_SHA256 = "7d3440338924e9a79834bd18cc570498ea2dfd21a4942257c0b44bde25e95f38";
const LEAGUE_DATE = "2026-12-29";
const GAME_COUNT = 11;
const DISPLAY_COUNT = 8;
const BASELINE_GOALS = 58 / 9;
const HEX_DIGEST = /^[0-9a-f]{64}$/;

function officialId(value) {
  if (!["number", "string"].includes(typeof value) || !/^[1-9][0-9]{9}$/.test(String(value))) {
    throw new Error("Invalid official NHL game ID");
  }
  return String(value);
}

function time(value) {
  if (typeof value !== "string" || !/(?:Z|[+-]\d{2}:\d{2})$/.test(value)) {
    throw new Error("A timestamp must include its UTC offset");
  }
  const instant = Date.parse(value);
  if (!Number.isFinite(instant)) {
    throw new Error("Invalid timestamp");
  }
  return instant;
}

function measure(pairs, column) {
  let signedSum = 0;
  let absoluteSum = 0;
  for (const pair of pairs) {
    const prediction = pair[column];
    if (!Number.isFinite(prediction) || prediction < 0) {
      throw new Error("Invalid frozen goal estimate");
    }
    const error = prediction - pair.finalTotal;
    signedSum += error;
    absoluteSum += Math.abs(error);
  }
  return {
    mean_absolute_error: absoluteSum / pairs.length,
    mean_forecast_minus_final: signedSum / pairs.length,
  };
}

function compare(pairs, puckcastKey) {
  const metrics = {
    momentum: measure(pairs, "momentum"),
    puckcast: measure(pairs, puckcastKey),
    baseline: measure(pairs, "baseline"),
  };
  const mae = (name) => metrics[name].mean_absolute_error;
  return {
    games: pairs.length,
    metrics,
    paired_mae_differences: {
      momentum_minus_puckcast: mae("momentum") - mae("puckcast"),
      momentum_minus_baseline: mae("momentum") - mae("baseline"),
      puckcast_minus_baseline: mae("puckcast") - mae("baseline"),
    },
  };
}

/**
 * Evaluate the frozen A3.11 external goal point forecasts.
 * Call only for the separate publisher panel. Supply NHL finals and actual starts
 * already checked against the original official receipt bytes. This function
 * performs no retrieval and does not read or grade native holdout records.
 */
export function evaluatePublisherGoals(frozenText, officialFinals) {
  const digest = createHash("sha256").update(frozenText, "utf8").digest("hex");
  if (digest !== FROZEN_GOALS_SHA256) {
    throw new Error("Unexpected frozen goal panel digest");
  }

  const forecasts = JSON.parse(frozenText).rows;
  const games = new Map(forecasts.map((row) => [officialId(row.game_id), row]));
  if (forecasts.length !== GAME_COUNT || games.size !== GAME_COUNT) {
    throw new Error("Frozen goal schedule must have 11 distinct games");
  }

  const eligible = new Map();
  for (const official of officialFinals) {
    const id = officialId(official.game_id);
    const forecast = games.get(id);
    if (!forecast || eligible.has(id)) {
      throw new Error("Unexpected or duplicate official game");
    }
    if (official.date !== LEAGUE_DATE || official.date !== forecast.league_date ||
        official.away !== forecast.away || official.home !== forecast.home) {
      throw new Error("Official matchup differs from the frozen schedule");
    }
    const scheduled = time(official.scheduled_utc);
    if (scheduled !== time(forecast.scheduled_utc)) {
      throw new Error("Schedule revision requires adjudication");
    }
    const deadline = Math.min(scheduled, time(official.actual_start_utc));
    const received = Math.max(
      time(forecast.momentum_original_received_utc),
      time(forecast.puckcast_original_received_utc),
    );
    if (received >= deadline) {
      throw new Error("A frozen publisher forecast missed the pregame cutoff");
    }
    if (typeof official.actual_start_sha256 !== "string" ||
        typeof official.official_final_sha256 !== "string" ||
        !HEX_DIGEST.test(official.actual_start_sha256) ||
        !HEX_DIGEST.test(official.official_final_sha256)) {
      throw new Error("Official start and final receipt digests are required");
    }
    const away = official.away_goals;
    const home = official.home_goals;
    if (official.status !== "FINAL" || ![away, home].every(Number.isSafeInteger) ||
        away < 0 || home < 0 || away === home || !Number.isSafeInteger(away + home)) {
      throw new Error("Expected the adjudicated NHL final with overtime and shootout rules applied");
    }

    const original = forecast.original_goal_estimates;
    eligible.set(id, {
      momentum: original.momentum_card_sum,
      embedded: original.puckcast_expected_total,
      display: original.puckcast_display_sum,
      baseline: BASELINE_GOALS,
      finalTotal: away + home,
    });
  }
  const missing = [...games.keys()].filter((id) => !eligible.has(id)).sort();
  if (missing.length) {
    return { expected: GAME_COUNT, verified: eligible.size, missing, primary: null, display: null };
  }

  const pairs = [...games.keys()].sort().map((id) => eligible.get(id));
  const displayRows = pairs.filter((pair) => pair.display !== null);
  if (displayRows.length !== DISPLAY_COUNT) {
    throw new Error("Unexpected visible PuckCast denominator");
  }
  return {
    expected: GAME_COUNT,
    verified: eligible.size,
    missing,
    primary: compare(pairs, "embedded"),
    display: compare(displayRows, "display"),
  };
}
