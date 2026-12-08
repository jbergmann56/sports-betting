"""Historical arithmetic replay only; not an R13 scoring or release adapter."""
from math import exp, isfinite


def replay(dog_odds, favorite_odds, total, favorite_srs, *, stage):
    """Reproduce original Week 12 arithmetic; source authentication is external."""
    result = {"production_authorized": False, "release_authorized": False,
              "probability": None, "ev": None, "full_kelly": None}
    if stage != "historical_regular_season":
        return result | {"status": "DOMAIN_UNVERIFIED"}
    if any(v is None for v in (dog_odds, favorite_odds, total)):
        return result | {"status": "MISSING_INPUT"}
    d, f, t = map(float, (dog_odds, favorite_odds, total))
    if not all(isfinite(v) for v in (d, f, t)) or d < 100 or f > -100 or t <= 0:
        raise ValueError("Invalid paired American prices or total")
    if not (250 <= d <= 400 and 45 <= t <= 55):
        return result | {"status": "ORIGINAL_ELIGIBILITY_EXCLUDED"}
    if favorite_srs is None:
        return result | {"status": "MISSING_SRS"}
    srs = float(favorite_srs)
    if not isfinite(srs):
        raise ValueError("Invalid SRS")
    a, b = 100 / (100 + d), -f / (100 - f)
    anchor = a / (a + b)
    p = anchor / (anchor + (1 - anchor) * exp(-.10)) if srs < 10 else anchor
    ev = p * (1 + d / 100) - 1
    return result | {"status": "HISTORICAL_ARITHMETIC_ONLY", "anchor": anchor,
                     "probability": p, "ev": ev,
                     "full_kelly": max(0, ev / (d / 100)) if srs < 10 else 0.0}
