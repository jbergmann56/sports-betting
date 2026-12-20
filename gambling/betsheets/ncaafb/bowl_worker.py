"""Run only as an isolated subprocess with a verified R13 extraction."""

import json
import sys
from pathlib import Path


def main():
    root, output = map(Path, sys.argv[1:3])
    sys.path.insert(0, str(root / "tools"))
    from score_all import score
    from sports_platform.models.cfb_features import compute

    feature_path = output / "features.csv"
    frame, receipt = compute(
        output / "model_input.csv", 16, sys.argv[3], sys.argv[4], retrospective=True
    )
    frame = frame[frame.week == 16]
    frame.to_csv(feature_path, index=False)
    by_id = {r["game_id"]: r for r in frame.to_dict("records")}
    extra = output / "playoff_input.csv"
    if extra.exists():
        late, meta = compute(extra, 16, sys.argv[3], sys.argv[4], retrospective=True)
        late = late[late.game_id.astype(str).str.startswith("CFP_")]
        late.to_csv(output / "playoff_features.csv", index=False)
        by_id.update({r["game_id"]: r for r in late.to_dict("records")})
        receipt["playoff_extension"] = meta
    board = json.loads((output / "board_input.json").read_bytes())
    features = [
        dict(
            by_id[q["reference_id"]],
            matchup=q["away"] + " @ " + q["home"],
            source=(
                "R13_CFP_EXTENSION_RESEARCH_2026"
                if str(q["reference_id"]).startswith("CFP_")
                else "R13_REGULAR_SEASON_EXTRAPOLATION_2026"
            ),
        )
        for q in board
        if q["reference_id"]
    ]
    rows = []
    for day in sorted({q["tip"][:10] for q in board}):
        rows.extend(score(board, features, day))
    if len(rows) != len(board) * 10 or any(r["production"] != "NO" for r in rows):
        raise ValueError("Unexpected frozen R13 output")
    (output / "frozen_output.json").write_text(
        json.dumps(dict(receipt=receipt, rows=rows), allow_nan=False), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
