"""Summarize the private recordings without exporting speech or transcripts."""

from experiments.bench_voice import ROOT, errors
from statistics import median
from collections import defaultdict
import json
import csv


def export():
    groups = defaultdict(list)
    for file in sorted(ROOT.glob("*-*-*.json")):
        row = json.loads(file.read_text("utf8"))
        n, e, d, i = errors(row["reference"], "".join(part[2] for part in row["rows"]))
        assert (n, e, d, i) == tuple(row[k] for k in ("n", "errors", "deletions", "insertions"))
        groups[row["case"], row["method"]].append(row)
    records = []
    identities = {}
    for (case, method), rows in sorted(groups.items()):
        assert len(rows) == (3 if case.startswith("holdout") else 1)
        r = rows[0]
        for item in rows:
            assert (item["hash"], item["reference"]) == identities.setdefault(
                case, (r["hash"], r["reference"])
            )
            assert item["rows"] == r["rows"], "Variable outputs require separate accuracy measurements"
        times = [round(item["seconds"], 5) for item in rows]
        records.append(
            dict(
                case=case,
                method=method,
                duration_s=round(r["duration"], 4),
                chars=r["n"],
                errors=r["errors"],
                deletions=r["deletions"],
                insertions=r["insertions"],
                substitutions=r["errors"] - r["deletions"] - r["insertions"],
                cer_pct=round(100 * r["errors"] / r["n"], 4),
                median_s=median(times),
                runs=len(rows),
                times_s="|".join(map(str, times)),
            )
        )
    if not records:
        raise ValueError("No benchmark files found")
    dest = ROOT
    dest.mkdir(exist_ok=True)
    with (dest / "voice-results.csv").open("w", encoding="utf-8-sig", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
    for prefix in [("mix", "tts", "fresh"), "holdout", "short", "pad30", "pad31"]:
        for method in ("full", "fixed", "quiet", "energy"):
            rows = [r for r in records if r["case"].startswith(prefix) and r["method"] == method]
            if not rows:
                continue
            n = sum(r["chars"] for r in rows)
            e = sum(r["errors"] for r in rows)
            print(
                prefix,
                method,
                len(rows),
                n,
                e,
                round(e / n * 100, 3),
                sum(r["deletions"] for r in rows),
                round(median(r["median_s"] for r in rows), 4),
            )
    return records


if __name__ == "__main__":
    export()
