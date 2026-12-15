"""Compare V2 segmentation methods on a saved local interview."""

import numpy as np


def boundaries(x, sr):
    hop = sr // 50
    rms = np.sqrt(np.mean(x[: len(x) // hop * hop].reshape(-1, hop) ** 2, axis=1))
    quiet = rms < max(0.003, min(0.01, np.percentile(rms, 15) * 2))
    edges = np.diff(np.r_[0, quiet, 0].astype(int))
    pauses = [
        (a + b) // 2 * hop
        for a, b in zip(np.where(edges == 1)[0], np.where(edges == -1)[0])
        if b - a >= 10
    ]
    pos = 0
    while len(x) - pos > 22 * sr:
        candidates = [i for i in pauses if 8 * sr <= i - pos <= 20 * sr]
        pos = min(candidates, key=lambda i: abs(i - pos - 15 * sr), default=pos + 15 * sr)
        yield pos
