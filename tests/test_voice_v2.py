import unittest
import io
import wave


def wav(seconds):
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as f:
        f.setparams((1, 2, 16000, 0, "NONE", "NONE"))
        f.writeframes(bytes(2 * int(seconds * 16000)))
    return buffer.getvalue()


from unittest.mock import patch
from voice.glossary import Glossary
from voice.personalized import accept, recognize, ready


class VoiceTests(unittest.TestCase):
    def test_scope(self):
        g = Glossary.extract("Redis, REST API", "Docker")
        text = "레디스에 래스트 API를 도커로 출원했습니다."
        self.assertEqual(g.apply(text)["normalized"], "Redis에 REST API를 Docker로 출원했습니다.")
        self.assertEqual(Glossary.extract("").apply(text)["normalized"], text)

    def test_choices(self):
        g = Glossary.extract("Docker Kubernetes QLoRA")
        text = "도거를 코베네티스에 규로라를 도거로"
        review = g.apply(text)
        for i in [1, 0, 1, 0]:
            accept(review, i)
        self.assertEqual(review["normalized"], "Docker를 Kubernetes에 QLoRA를 Docker로")
        self.assertEqual(review["raw"], text)

    @patch("voice.personalized.request_v2")
    def test_v2(self, call):
        call.return_value = {"answer_text": "레디스에 저장"}
        self.assertEqual(
            recognize(wav(5), "local-v2", Glossary.extract("Redis"))["normalized"], "Redis에 저장"
        )
        call.return_value = {"answer_text": ""}
        with self.assertRaises(ValueError):
            recognize(wav(5), "local-v2", Glossary.extract(""))
        call.side_effect = RuntimeError()
        self.assertFalse(ready())

    def test_whisper_context(self):
        g = Glossary.extract("Whisper, Redis")
        text = "레디스에 저장했습니다. 또한 리스프가 개발 전문 용어를 잘못 인식하는 문제를 발견했습니다."
        review = g.apply(text)
        self.assertIn("리스프가", review["normalized"])
        self.assertEqual([x["term"] for x in review["suggestions"]], ["Whisper"])
        accept(review, 0)
        self.assertIn("Whisper가", review["normalized"])
        self.assertEqual(review["raw"], text)
        self.assertFalse(Glossary.extract("Redis").apply(text)["suggestions"])
        for negative in (
            "리스프를 배웠습니다.",
            "리스프 언어로 음성 인식을 구현했습니다.",
            "음성 인식 모델을 만들었습니다. 리스프를 배웠습니다.",
            "리스프의 매크로로 자막을 처리했습니다.",
        ):
            self.assertFalse(g.apply(negative)["suggestions"], negative)

    @patch("voice.personalized.request_v2")
    def test_duration_boundary_and_coverage(self, call):
        call.return_value = {"answer_text": "답변"}
        for length in (10, 29.9, 30, 30.1, 65.6, 120):
            call.reset_mock()
            r = recognize(wav(length), "local-v2", Glossary.extract(""))
            self.assertEqual(r["strategy"], "quiet" if length > 30 else "full")
            frames = []
            for args in call.call_args_list:
                with wave.open(io.BytesIO(args.args[0])) as f:
                    frames.append(f.getnframes())
            self.assertEqual(sum(frames), int(length * 16000))
            self.assertLessEqual(max(frames), 30 * 16000)
        self.assertEqual(
            recognize(wav(50), "local-v2", Glossary.extract(""), split_long=False)["strategy"], "full"
        )

    @patch("voice.personalized.request_v2")
    def test_blank_portion(self, call):
        call.side_effect = [{"answer_text": "첫 문장"}, {"answer_text": ""}]
        r = recognize(wav(32), "local-v2", Glossary.extract(""))
        self.assertTrue(r["needs_review"])
