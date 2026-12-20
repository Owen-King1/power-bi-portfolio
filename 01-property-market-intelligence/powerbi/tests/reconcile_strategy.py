"""Compare all Desktop ranks, scores and deterministic shortlist positions to the CSV factors."""
import csv
import math
from pathlib import Path
import sys
import tomllib

if __package__:
    from .reconcile_screening import ROOT, reference
else:
    from reconcile_screening import ROOT, reference


def rank(values):
    n = len(values)
    if n < 2:
        return {}
    ordered = sorted(values.values())
    return {key: 2 * ordered.index(x) + ordered.count(x) - 1
            for key, x in values.items()}


def verify(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        results = {}
        for row in csv.reader(f):
            if not row or "Preference" in row[0]:
                continue
            strategy, mode, code, score, pos, shortlist = row
            key = strategy, mode, code
            if key in results:
                raise ValueError(key)
            results[key] = float(score), int(pos), int(shortlist or 0)
    settings = tomllib.loads((ROOT / "python/settings.toml").read_text(encoding="utf8"))
    raw = {}
    areas = list(reference(raw))
    for mode, index in (("Include", 4), ("Exclude", 5)):
        codes = [row[0] for row in areas if row[index]]
        pct = [rank({c: raw[c][i] * direction for c in codes})
               for i, direction in enumerate((1, -1, 1, -1, 1))]
        for key, weights in settings["weights"].items():
            name = key.replace("_", " ").capitalize()
            scores = {c: sum(p[c] * w for p, w in zip(pct, weights.values(), strict=True))
                      * 50 / ((len(codes) - 1) * sum(weights.values())) for c in codes}
            ordered = sorted(codes, key=lambda c: (-scores[c], c))
            print(mode, name, ordered[:5])
            for i, c in enumerate(ordered, 1):
                score, pos, shortlist = results.pop((name, mode, c))
                expected = 1 + sum(v > scores[c] for v in scores.values())
                if not (math.isclose(score, scores[c], abs_tol=1e-8) and pos == expected
                        and shortlist == (i if i <= 5 else 0)):
                    raise ValueError((name, mode, c, score, scores[c], pos, expected, shortlist, i))
    if results:
        raise ValueError("Unexpected extra peers")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
