"""Verify the published metrics with only the standard library, no WAVs or GPU."""

import csv
from collections import defaultdict
from pathlib import Path
from statistics import median


def audit():
    grouped = defaultdict(dict)
    with Path("reports/voice-results.csv").open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            case = r["case"]
            method = r["method"]
            assert method not in grouped[case]
            for key in ("chars", "errors", "deletions", "insertions", "substitutions", "runs"):
                r[key] = int(r[key])
            assert r["errors"] == r["deletions"] + r["insertions"] + r["substitutions"]
            assert round(100 * r["errors"] / r["chars"], 4) == float(r["cer_pct"])
            times = [float(x) for x in r["times_s"].split("|")]
            assert median(times) == float(r["median_s"])
            assert len(times) == r["runs"] == (3 if case.startswith("holdout") else 1)
            grouped[case][method] = r
    assert len(grouped) == 45
    for name, group in grouped.items():
        methods = {"full", "quiet"}
        if not name.startswith(("holdout", "pad")):
            methods.update({"energy", "fixed"})
        assert set(group) == methods
        assert len({(r["chars"], r["duration_s"]) for r in group.values()}) == 1
    for label, prefixes, expected in (
        ("short", ("short",), (5, 520, 34, 37)),
        ("long", ("mix", "tts", "fresh"), (24, 6162, 925, 345)),
        ("holdout", ("holdout",), (6, 1867, 114, 36)),
        ("pad30", ("pad30",), (5, 520, 34, 34)),
        ("pad31", ("pad31",), (5, 520, 66, 34)),
    ):
        pairs = [pair for name, pair in grouped.items() if name.startswith(prefixes)]
        n = sum(p["full"]["chars"] for p in pairs)
        errs = [sum(p[m]["errors"] for p in pairs) for m in ("full", "quiet")]
        assert (len(pairs), n, *errs) == expected
        diff = [p["quiet"]["errors"] - p["full"]["errors"] for p in pairs]
        print(
            label,
            f"{100 * errs[0] / n:.2f}% -> {100 * errs[1] / n:.2f}%",
            "better/equal/worse",
            sum(x < 0 for x in diff),
            diff.count(0),
            sum(x > 0 for x in diff),
        )


if __name__ == "__main__":
    audit()
