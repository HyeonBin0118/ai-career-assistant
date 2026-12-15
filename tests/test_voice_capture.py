import unittest
from unittest.mock import patch
import soundfile as sf
import numpy as np
from voice import recorder


class CaptureTests(unittest.TestCase):
    def record(self, levels, delay, limit=120):
        state = {}
        values = iter(levels)
        with (
            patch.object(recorder, "MAX_DURATION", limit),
            patch.object(recorder.sd, "InputStream") as stream,
            patch.object(recorder.sd, "sleep") as sleep,
        ):

            def tick(_ms):
                data = np.full((1600, 1), next(values, 0), dtype="float32")
                stream.call_args.kwargs["callback"](data, 1600, None, None)

            sleep.side_effect = tick
            path = recorder.record_until_silence(shared_state=state, silence_seconds=delay)
            try:
                return sf.info(path).frames / 16000 if path else 0, state
            finally:
                recorder.cleanup_audio_file(path)

    def test_mid_answer_pause(self):
        samples = [0.2] * 5 + [0] * 30 + [0.2] * 10 + [0] * 50
        self.assertEqual(self.record(samples, 2)[0], 2.5)
        self.assertEqual(self.record(samples, 4)[0], 8.5)

    def test_silent(self):
        self.assertEqual(self.record([], 4, 2)[0], 0)

    def test_length_limit(self):
        duration, state = self.record([0.2] * 1300, 4)
        self.assertEqual(duration, 120)
        self.assertTrue(state["limit"])
