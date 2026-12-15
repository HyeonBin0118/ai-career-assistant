"""Local V2 segmentation benchmark. Inputs and raw outputs stay under local_data."""

import csv
import hashlib
import io
import json
import random
import subprocess
import sys
import time
import unicodedata
from pathlib import Path
import numpy as np
import soundfile as sf
from experiments.compare_long import boundaries
from voice.personalized import request_v2, compare_segments

ROOT = Path("local_data/long_eval")
ROOT.mkdir(exist_ok=True, parents=True)
DESK = Path.home() / "Desktop"
SR = 16000


def audio(p):
    return np.frombuffer(
        subprocess.check_output(
            [
                "ffmpeg",
                "-loglevel",
                "error",
                "-i",
                str(p),
                "-ar",
                "16000",
                "-ac",
                "1",
                "-f",
                "s16le",
                "-",
            ]
        ),
        dtype="<i2",
    )


def encode(x):
    buf = io.BytesIO()
    sf.write(buf, x, SR, format="WAV", subtype="PCM_16")
    return buf.getvalue()


def cases(only_fresh=False):
    for p in sorted((ROOT / "fresh").glob("*.wav")):
        yield p.stem, audio(p), p.with_suffix(".txt").read_text("utf8").strip()
    if only_fresh:
        return
    folder = DESK / "interview-stt/runs/final_spoken"
    bank = [
        (audio(p), p.with_suffix(".txt").read_text("utf-8-sig").strip())
        for p in sorted(folder.glob("answer??.wav"))
    ]
    assert len(bank) == 5
    for i, (x, t) in enumerate(bank):
        yield "short" + str(i + 1), x, t
    for k in (2, 3):
        for i in range(5):
            subset = [bank[(i + j) % 5] for j in range(k)]
            yield (
                f"mix{k}_{i + 1}",
                np.concatenate([a for a, b in subset]),
                " ".join(b for a, b in subset),
            )
    folder = DESK / "ko-interview-tts"
    rows = list(csv.DictReader((folder / "manifest_3voices.csv").open(encoding="utf-8-sig")))
    for i, voice in enumerate(sorted({r["voice"] for r in rows})):
        items = sorted([r for r in rows if r["voice"] == voice], key=lambda r: r["id"])
        for j in range(2):
            sub = items[j * 15 : j * 15 + 15]
            yield (
                f"tts{i + 1}_{j + 1}",
                np.concatenate([audio(folder / r["file"]) for r in sub]),
                " ".join(r["text"] for r in sub),
            )

    for i, (x, t) in enumerate(bank, 1):
        for duration in (30, 31):
            yield f"pad{duration}_{i}", np.pad(x, (0, SR * duration - len(x))), t


def norm(s):
    return "".join(c for c in unicodedata.normalize("NFKC", s).lower() if c.isalnum())


def errors(ref, pred):
    a, b = norm(ref), norm(pred)
    prev = [(j, 0, j) for j in range(len(b) + 1)]
    for i, u in enumerate(a, 1):
        cur = [(i, i, 0)]
        for j, v in enumerate(b, 1):
            cost, d, ins = prev[j - 1]
            z = prev[j]
            w = cur[-1]
            cur.append(
                min((cost + (u != v), d, ins), (z[0] + 1, z[1] + 1, z[2]), (w[0] + 1, w[1], w[2] + 1))
            )
        prev = cur
    return len(a), *prev[-1]


def infer(method, x):
    wav = encode(x)
    if method == "quiet":
        return compare_segments(wav)
    if method == "full":
        cuts = []
    elif method == "fixed":
        cuts = list(range(15 * SR, len(x), 15 * SR))
    elif method == "energy":
        cuts = [int(a) for a in boundaries(x.astype(float) / 32768, SR)]
    else:
        raise ValueError(method)
    return [
        (a / SR, b / SR, request_v2(encode(x[a:b]))["answer_text"])
        for a, b in zip([0] + cuts, cuts + [len(x)])
    ]


def measure(label, x, t, methods=("full", "fixed", "quiet", "energy"), rep=0):
    order = list(methods)
    random.Random(label + str(rep)).shuffle(order)
    for method in order:
        out = ROOT / f"{label}-{method}-{rep}.json"
        h = hashlib.sha256(x.tobytes()).hexdigest()
        if out.exists():
            saved = json.loads(out.read_text("utf8"))
            assert saved["hash"] == h and saved["reference"] == t
            continue
        start = time.perf_counter()
        rows = infer(method, x)
        elapsed = time.perf_counter() - start
        n, e, d, ins = errors(t, " ".join(r[2] for r in rows))
        data = dict(
            case=label,
            method=method,
            rep=rep,
            hash=h,
            duration=len(x) / SR,
            seconds=elapsed,
            n=n,
            errors=e,
            deletions=d,
            insertions=ins,
            reference=t,
            rows=rows,
        )
        out.write_text(json.dumps(data, ensure_ascii=False, indent=2), "utf8")
        print(label, method, n, e, d, round(elapsed, 2), flush=True)


if __name__ == "__main__":
    for label, x, t in cases(only_fresh=sys.argv[1:] == ["fresh"]):
        if not sys.argv[1:] or any(label.startswith(a) for a in sys.argv[1:]):
            if label.startswith("pad"):
                measure(label, x, t, ("full", "quiet"))
            else:
                measure(label, x, t)
