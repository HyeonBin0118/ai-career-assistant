"""Local speech recognition and per-interview transcript review."""

from pathlib import Path
import io
import soundfile as sf
import requests

URL = "http://127.0.0.1:8765"


def request_v2(path=None):
    with requests.Session() as http:
        http.trust_env = False
        if path is None:
            res = http.get(URL + "/health", timeout=(1, 2), allow_redirects=False)
        else:
            res = http.post(
                URL + "/transcribe",
                data=path if isinstance(path, bytes) else Path(path).read_bytes(),
                headers={"Content-Type": "audio/wav"},
                timeout=(2, 120),
                allow_redirects=False,
            )
        if res.status_code != 200:
            raise RuntimeError(f"V2 응답 오류 ({res.status_code})")
        return res.json()


def ready():
    try:
        info = request_v2()
        return info.get("status") == "ready" and info.get("model") == "local-v2"
    except (ValueError, RuntimeError, requests.RequestException):
        return False


def recognize(path, model, glossary, *, split_long=True):
    meta = {}
    if model == "local-v2":
        wav = path if isinstance(path, bytes) else Path(path).read_bytes()
        info = sf.info(io.BytesIO(wav))
        meta["duration"] = info.duration
        meta["strategy"] = "full"
        if split_long and info.frames > 30 * info.samplerate:
            rows = compare_segments(wav)
            meta.update(strategy="quiet", segments=rows)
            # Never send a partial transcript into a follow-up silently.
            if any(not line or "�" in line for _, _, line in rows):
                meta["needs_review"] = True
            text = " ".join(line for _, _, line in rows if line)
        else:
            text = request_v2(wav).get("answer_text", "")
    else:
        from voice.stt import transcribe

        text = transcribe(path, model)
    if not text or not text.strip():
        raise ValueError("음성을 인식하지 못했습니다. 다시 답변해 주세요.")
    return {**glossary.apply(text.strip()), **meta}


def accept(review, index):
    """Replace one occurrence and keep remaining offsets valid."""
    chosen = review["suggestions"][index]
    start, end = chosen["start"], chosen["end"]
    text = review["normalized"]
    if text[start:end] != chosen["original"]:
        raise ValueError("자막이 변경되었습니다.")
    delta = len(chosen["term"]) - (end - start)
    review["normalized"] = text[:start] + chosen["term"] + text[end:]
    review["suggestions"].pop(index)
    for opt in review["suggestions"]:
        if opt["start"] >= end:
            opt["start"] += delta
            opt["end"] += delta


def compare_segments(wav):
    """Independent local V2 requests, cutting near quiet points. No overlap or sample removal."""
    import numpy as np

    samples, rate = sf.read(io.BytesIO(wav), dtype="float32")
    start, end = 0, len(samples)
    step = max(1, rate // 20)
    rows = []
    while start < end:
        stop = end
        if end - start > rate * 22:
            options = range(start + 14 * rate, start + 19 * rate, step)
            stop = min(options, key=lambda i: np.mean(np.abs(samples[i - step : i + step])))
        buf = io.BytesIO()
        sf.write(buf, samples[start:stop], rate, format="WAV", subtype="PCM_16")
        text = request_v2(buf.getvalue()).get("answer_text", "").strip()
        rows.append((start / rate, stop / rate, text))
        start = stop
    return rows
