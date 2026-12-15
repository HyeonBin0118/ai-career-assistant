"""Run from repository root with python -m tests.voice_ui_check (no paid calls)."""

import os
from unittest.mock import patch
from pathlib import Path
from tempfile import TemporaryDirectory

os.environ.update(OPENAI_API_KEY="test", DATABASE_URL="sqlite://", CAREER_VOICE_ONLY="1")
from streamlit.testing.v1 import AppTest


def button(ui, label):
    return next(b for b in ui.button if label in b.label)


def respond(**kwargs):
    from types import SimpleNamespace as NS

    text = "어떻게 배포했나요?"
    if "평가 전문가" in kwargs["messages"][0]["content"]:
        text = (
            '{"tech":8,"logic":7,"communication":8,"specificity":7,"total":38,"summary":"테스트 총평"}'
        )
    return NS(choices=[NS(message=NS(content=text))])


with (
    TemporaryDirectory() as folder,
    patch("sounddevice.query_devices", return_value=[dict(name="test", max_input_channels=1)]),
    patch("voice.personalized.ready", return_value=True),
    patch("voice.tts.speak") as spoken,
    patch("openai.resources.chat.completions.Completions.create", side_effect=respond) as llm,
    patch("voice.recorder.record_until_silence", return_value=str(Path(folder) / "test.wav")),
    patch(
        "voice.personalized.request_v2",
        return_value={"answer_text": "도거를 사용해 레디스에 저장했습니다."},
    ) as asr,
    patch("requests.post") as post,
):
    post.return_value.json.return_value = {"session_id": 42}
    ui = AppTest.from_file(str(Path("streamlit_app.py").resolve()), default_timeout=30).run()
    assert not ui.exception, ui.exception
    ui.text_input[0].input("Test")
    ui.text_input[1].input("Backend")
    ui.text_area[0].input("Redis Docker").run()
    from openai import APIConnectionError
    from httpx import Request

    llm.side_effect = APIConnectionError(request=Request("POST", "https://example.invalid"))
    button(ui, "면접 시작").click().run()
    assert ui.error and not ui.exception
    llm.side_effect = respond
    button(ui, "면접 시작").click().run()
    for i in range(10):
        import wave

        with wave.open(str(Path(folder) / "test.wav"), "wb") as wav:
            wav.setparams((1, 2, 16000, 0, "NONE", "NONE"))
            wav.writeframes(bytes(32000 * (35 if i == 0 else 15)))
        if i == 1:
            asr.side_effect = RuntimeError("disconnected")
        button(ui, "답변하기").click().run()
        if i == 1:
            assert ui.session_state.voice_turn == 1 and ui.session_state.voice_waiting_wav
            asr.side_effect = None
            button(ui, "같은 녹음으로 V2 재시도").click().run()
            assert "voice_waiting_wav" not in ui.session_state
        if i == 0:
            button(ui, "분할 전 결과와 비교").click().run()
            assert len(ui.session_state.voice_pending["segments"]) == 2
        assert not ui.exception, ui.exception
        for _ in range(2 if i == 0 else 1):
            button(ui, "도거").click().run()
        assert ui.text_area[0].value == " ".join(
            ["Docker를 사용해 Redis에 저장했습니다."] * (2 if i == 0 else 1)
        ), ui.text_area[0].value
        if i in (0, 9):
            llm.side_effect = APIConnectionError(request=Request("POST", "https://example.invalid"))
        button(ui, "이 답변으로 진행").click().run()
        if i in (0, 9):
            assert ui.session_state.voice_turn == i
            llm.side_effect = respond
            button(ui, "같은 답변으로 재시도").click().run()
        assert not ui.exception, ui.exception
    assert (
        len(
            [
                m
                for m in post.call_args.kwargs["json"]["conversation"]
                if m["content"].startswith("Docker를 사용해 Redis에 저장했습니다.")
            ]
        )
        == 10
    )
    assert spoken.call_count == 11
    button(ui, "총평 듣기").click().run()
    spoken.assert_called_with("테스트 총평")
    # Replay the payload against an isolated in-memory DB; no personal records.
    from app.api.v1.sessions import VoiceInterviewSave, save_voice_session, get_session_history
    from app.database import Base, SessionLocal, engine
    from app.schemas import SessionHistory

    assert str(engine.url) == "sqlite://"
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        result = save_voice_session(VoiceInterviewSave(**post.call_args.kwargs["json"]), db)
        saved = SessionHistory.model_validate(get_session_history(result["session_id"], db))
        assert len(saved.questions) == 10
        for q in saved.questions:
            assert len(q.answers) == 1 and "Docker" in q.answers[0].answer_text
            assert q.answers[0].evaluation.feedback == "테스트 총평"
    print("10 turns, recovery, confirmed text, report, TTS calls and SQLite history OK")
