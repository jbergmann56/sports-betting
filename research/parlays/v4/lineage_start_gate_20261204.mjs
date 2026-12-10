// Research-only candidate lineage hardening; not independent artifact authentication.
// Run: node research/parlays/v4/lineage_start_gate_20261204.mjs
export const check = (s,m)=>{const keys=["score_id","quote_id","release_id","artifact_sha256","feature_sha256","scored_at_utc","start_utc"];const t=x=>typeof x==="string"&&/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$/.test(x)&&new Date(x).toISOString().replace(".000","")===x?Date.parse(x):NaN;if(keys.some(k=>typeof s[k]!=="string"||!s[k]))return false;if(![s.artifact_sha256,s.feature_sha256].every(x=>/^[a-f0-9]{64}$/.test(x)))return false;const matches=m.filter(x=>keys.every(k=>x[k]===s[k]));return matches.length===1&&t(s.scored_at_utc)<t(s.start_utc)&&t(matches[0].feature_cutoff_utc)<=t(s.scored_at_utc)&&t(matches[0].release_frozen_utc)<=t(s.scored_at_utc)};
const cases = [
  [
    {
      "score_id": "s",
      "quote_id": "q",
      "release_id": "r",
      "artifact_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "feature_sha256": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
      "scored_at_utc": "2026-11-09T22:05:00Z",
      "start_utc": "2026-11-09T23:00:00Z"
    },
    [
      {
        "score_id": "s",
        "quote_id": "q",
        "release_id": "r",
        "artifact_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "feature_sha256": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
        "scored_at_utc": "2026-11-09T22:05:00Z",
        "start_utc": "2026-11-09T23:00:00Z",
        "feature_cutoff_utc": "2026-11-09T22:00:00Z",
        "release_frozen_utc": "2026-11-08T00:00:00Z"
      }
    ],
    true
  ],
  [
    {
      "score_id": "s",
      "quote_id": "q",
      "release_id": "r",
      "artifact_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "feature_sha256": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
      "scored_at_utc": "2026-11-09T22:05:00Z",
      "start_utc": "2026-11-09T23:00:00Z"
    },
    [
      {
        "score_id": "s",
        "quote_id": "q",
        "release_id": "r",
        "artifact_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "feature_sha256": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
        "scored_at_utc": "2026-11-09T22:05:00Z",
        "start_utc": "2026-11-10T23:00:00Z",
        "feature_cutoff_utc": "2026-11-09T22:00:00Z",
        "release_frozen_utc": "2026-11-08T00:00:00Z"
      }
    ],
    false
  ],
  [
    {
      "score_id": "s",
      "quote_id": "q",
      "release_id": "r",
      "artifact_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "feature_sha256": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
      "scored_at_utc": "2026-11-09T22:05:00Z",
      "start_utc": "2026-11-09T23:00:00Z"
    },
    [
      {
        "score_id": "s",
        "quote_id": "q",
        "release_id": "r",
        "artifact_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "feature_sha256": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
        "scored_at_utc": "2026-11-09T22:05:00Z",
        "start_utc": "2026-11-09T23:00:00Z",
        "feature_cutoff_utc": "2026-11-09T22:00:00Z",
        "release_frozen_utc": "2026-11-08T00:00:00Z"
      },
      {
        "score_id": "s",
        "quote_id": "q",
        "release_id": "r",
        "artifact_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "feature_sha256": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
        "scored_at_utc": "2026-11-09T22:05:00Z",
        "start_utc": "2026-11-09T23:00:00Z",
        "feature_cutoff_utc": "2026-11-09T22:00:00Z",
        "release_frozen_utc": "2026-11-08T00:00:00Z"
      }
    ],
    false
  ],
  [
    {
      "score_id": "s",
      "quote_id": "q",
      "release_id": "r",
      "artifact_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "feature_sha256": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
      "scored_at_utc": "2026-11-09T22:05:00Z",
      "start_utc": "2026-11-09T23:00:00Z"
    },
    [
      {
        "score_id": "s",
        "quote_id": "q",
        "release_id": "r",
        "artifact_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "feature_sha256": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
        "scored_at_utc": "2026-11-09T22:05:00Z",
        "start_utc": "2026-11-09T23:00:00Z",
        "feature_cutoff_utc": "2026-11-09T23:00:00Z",
        "release_frozen_utc": "2026-11-08T00:00:00Z"
      }
    ],
    false
  ],
  [
    {
      "score_id": "s",
      "quote_id": "q",
      "release_id": "r",
      "artifact_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "feature_sha256": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
      "scored_at_utc": "2026-11-09T22:05:00Z",
      "start_utc": "2026-11-09T22:05:00Z"
    },
    [
      {
        "score_id": "s",
        "quote_id": "q",
        "release_id": "r",
        "artifact_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "feature_sha256": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
        "scored_at_utc": "2026-11-09T22:05:00Z",
        "start_utc": "2026-11-09T23:00:00Z",
        "feature_cutoff_utc": "2026-11-09T22:00:00Z",
        "release_frozen_utc": "2026-11-08T00:00:00Z"
      }
    ],
    false
  ]
];
for(const [a,b,c] of cases)if(check(a,b)!==c)throw Error("failed");
console.log("5 synthetic checks passed");
// Checkpoint: previous gate omitted start_utc from manifest matching.
// V4.2b remains partial: actual artifact bytes and independent timestamp evidence unavailable.
// Next: verify external authority manifests; prospective capture remains pending.
// No empirical observations, combined prices, or production changes.
