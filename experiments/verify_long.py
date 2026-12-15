"""Exercise the production recognizer with one private pilot WAV, no cloud calls."""

import hashlib
import json
import sys
import time
from pathlib import Path
from voice.personalized import recognize
from voice.glossary import Glossary
from experiments.bench_voice import errors


def run(folder):
    raw = (folder / "original.wav").read_bytes()
    recorded = json.loads((folder / "recognition.json").read_text("utf8"))
    assert hashlib.sha256(raw).hexdigest() == recorded["sha256"]
    ref = (folder / "reference.txt").read_text("utf8")
    glossary = Glossary.extract("FastAPI, PostgreSQL, SQLAlchemy")
    results = []
    for i in range(3):
        for enabled in [False, True] if i != 1 else [True, False]:
            start = time.perf_counter()
            r = recognize(raw, "local-v2", glossary, split_long=enabled)
            elapsed = time.perf_counter() - start
            assert r["strategy"] == ("quiet" if enabled else "full")
            assert r["raw"] == (
                " ".join(row[2] for row in recorded["segments"]) if enabled else recorded["raw"]
            )
            if enabled:
                assert "평가 결과가 필요했습니다" in r["raw"] and "테이블을 분리" in r["raw"]
                assert r["needs_review"]
            n, e, d, ins = errors(ref, r["raw"])
            results.append(
                dict(
                    strategy=r["strategy"],
                    n=n,
                    errors=e,
                    deletions=d,
                    insertions=ins,
                    seconds=elapsed,
                    review=r.get("needs_review", False),
                )
            )
            print(results[-1], flush=True)
    (folder / "verified.json").write_text(json.dumps(results, indent=2), "utf8")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
