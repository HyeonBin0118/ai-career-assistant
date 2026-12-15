"""Run the installed recognition path on six held-out continuous prompts."""

import json
import time
import hashlib
from experiments.bench_voice import ROOT, audio, encode, errors, SR
from voice.personalized import recognize
from voice.glossary import Glossary


def run():
    files = sorted((ROOT / "holdout").glob("holdout*.wav"))
    assert len(files) == 6
    for rep in range(3):
        for i, p in enumerate(files):
            ref = p.with_suffix(".txt").read_text("utf8")
            x = audio(p)
            wav = encode(x)
            for split in (True, False) if (i + rep) % 2 else (False, True):
                method = "quiet" if split else "full"
                out = ROOT / f"{p.stem}-{method}-{rep}.json"
                if out.exists():
                    previous = json.loads(out.read_text("utf8"))
                    assert (
                        previous["hash"] == hashlib.sha256(x.tobytes()).hexdigest()
                        and previous["reference"] == ref
                    )
                    continue
                start = time.perf_counter()
                r = recognize(wav, "local-v2", Glossary.extract(""), split_long=split)
                seconds = time.perf_counter() - start
                assert r["strategy"] == method
                n, e, d, ins = errors(ref, r["raw"])
                data = dict(
                    case=p.stem,
                    method=method,
                    rep=rep,
                    hash=hashlib.sha256(x.tobytes()).hexdigest(),
                    duration=len(x) / SR,
                    seconds=seconds,
                    n=n,
                    errors=e,
                    deletions=d,
                    insertions=ins,
                    reference=ref,
                    rows=r.get("segments", [(0, len(x) / SR, r["raw"])]),
                )
                out.write_text(json.dumps(data, ensure_ascii=False, indent=2), "utf8")
                print(p.stem, method, n, e, d, round(seconds, 2), flush=True)


if __name__ == "__main__":
    run()
