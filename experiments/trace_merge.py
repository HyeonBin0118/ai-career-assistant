"""Replay V2 and capture raw decoder output immediately before pipeline merging.
Run with the interview-stt Python environment (transformers 4.46.3)."""

import hashlib
import json
import sys
from pathlib import Path
import soundfile as sf
import transformers
from transformers import pipeline


def main(folder, checkpoint):
    audio = folder / "original.wav"
    meta = json.loads((folder / "recognition.json").read_text("utf8"))
    assert hashlib.sha256(audio.read_bytes()).hexdigest() == meta["sha256"]
    samples, sr = sf.read(audio, dtype="float32")
    assert sr == 16000 and samples.ndim == 1
    pipe = pipeline(
        "automatic-speech-recognition",
        model=str(checkpoint.resolve()),
        device=0,
        chunk_length_s=30,
        stride_length_s=(2, 2),
    )
    post = pipe.postprocess
    trace = []

    def capture(outputs, **kwargs):
        offset = 0
        for out in outputs:
            length, left, right = out["stride"]
            start = offset - left
            text = pipe.tokenizer.decode(out["tokens"][0].tolist(), skip_special_tokens=True)
            trace.append(dict(start=start / sr, end=(start + length) / sr, text=text))
            offset = start + length - right
        return post(outputs, **kwargs)

    pipe.postprocess = capture
    merged = pipe(
        samples,
        generate_kwargs={"language": "ko", "task": "transcribe", "num_beams": 1, "do_sample": False},
    )["text"].strip()
    record = dict(
        segments=trace, merged=merged, match=merged == meta["raw"], transformers=transformers.__version__
    )
    (folder / "merge_trace.json").write_text(json.dumps(record, ensure_ascii=False, indent=2), "utf8")
    print(record)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
