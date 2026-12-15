# 긴 답변 인식 실험 재현

[분석 보고서](../reports/voice-study.md) · [결과 CSV](../reports/voice-results.csv)

## 결과만 검산하기

저장소 루트에서 Python 3.11로 실행한다. 원본 음성, GPU, OpenAI API 키가 없어도 된다.

```sh
python -m experiments.audit_results
```

CSV는 입력 45개와 방법별 결과 148행으로 구성된다. 24개 긴 비교 입력, 6개 별도 검증 입력, 짧은 원본 5개, 무음 길이 대조 10개를 구분한다. 반복 실행은 한 행의 times_s에 기록했다. 음성·자막 원문·API 키는 포함하지 않는다. 검산은 저장된 수치의 일관성을 확인하는 작업이며 음성을 새로 인식하지 않는다.

그래프와 독립 실행형 HTML은 저장소 루트에서 `python -m pip install Markdown` 후 `python -m experiments.render_report`로 다시 생성할 수 있다. 그래프는 공개 CSV를 읽으며, 해설은 reports/voice-study.md에서 가져온다.

## 음성 면접 앱

1. Windows에서 Python 3.11, FFmpeg, 마이크를 준비한다. 로컬 V2는 별도의 [interview-stt](https://github.com/HyeonBin0118/interview-stt)에서 학습한 모델과 GPU가 필요하다. 본인 녹음과 모델 가중치는 이 저장소에 포함하지 않는다.
2. STT 저장소 환경에서 `python serve_v2.py --model <학습한 모델 폴더>`를 실행한다. 주소는 127.0.0.1의 8765번 포트다. 실험 기준은 Whisper-base 기반 V2, Transformers 4.46.3, PyTorch 2.6.0+cu126, RTX 3060 12GB다.
3. 면접관과 대화할 때만 OPENAI_API_KEY를 환경 변수나 이 프로젝트의 .env에 설정한다. 설정이 없으면 기존 로컬 mock-interview-ai의 .env에서 동일한 키만 읽는다. 면접 질문과 평가는 OpenAI, 음성 합성은 Edge TTS를 사용한다. 음성 인식 실험 자체는 두 서비스 모두 필요 없다.
4. `start-voice.cmd`를 실행하고 http://127.0.0.1:8855 에서 음성 대화형 면접을 연다. 로컬 전용 FastAPI는 8011번 포트를 사용한다. 기존 서버나 운영 DB를 재시작할 필요가 없다. 기존 Whisper 모델을 직접 로드하려면 openai-whisper를 추가 설치한다.
5. 답변 확인 화면에서 원음과 자막을 확인한다. 파일 저장 버튼을 눌렀을 때만 원본 WAV와 인식 결과를 local_data/recordings에 별도 보존한다. 연습 기록 DB도 local_data 아래에 있으며 공개 저장소에서 제외한다.

## 공개 대본으로 합성 실험하기

저장소 루트에서 가상 환경을 활성화한 뒤 실행한다. Windows 한국어 Microsoft Heami 음성이 필요하다. 원본 실험은 Windows 로컬 합성기를 사용했다. 다른 합성기나 다른 학습 가중치로는 수치가 달라질 수 있다.

```sh
python -m pip install -r requirements-voice.txt
python -m experiments.prepare_voice_cases
python -m experiments.bench_voice fresh
python -m experiments.prepare_voice_cases --holdout
python -m experiments.check_holdout
python -m experiments.export_benchmark
```

- fresh는 8개 대본에 4개 방식을 무작위 순서로 한 번씩 적용한다. holdout은 결정 후 작성한 6개 대본에 기존과 새 방식의 순서를 교대해 각각 세 번 적용한다. 출력이 반복마다 다르면 집계가 중단되므로 원문을 먼저 검토한다.
- 나머지 실험에는 개인 녹음 원본이 필요하다. bench_voice.py의 DESK 아래 interview-stt/runs/final_spoken에 answer01~05의 wav 및 txt 쌍, ko-interview-tts에 manifest_3voices.csv와 파일이 준비되면 `python -m experiments.bench_voice`로 전체 비교를 실행할 수 있다. mix는 5개 원본을 순환하며 두 개 또는 세 개씩 이어 붙인다. tts는 화자별 30개 문장을 순서대로 15개씩 묶는다.
- full은 기존 V2, fixed는 15초 고정, quiet는 저음량 지점, energy는 20ms 프레임 에너지로 0.2초 이상 무음을 찾는 방식이다. 30초 이하 파일을 분할하는 것은 실험 대조군에 한정한다.
- 결과는 local_data/long_eval 아래에 캐시한다. 비교 모델이나 알고리즘을 바꿀 때는 이전 실행 폴더를 다른 이름으로 보존해 결과 혼합을 피한다. 새 CSV는 local_data/long_eval/voice-results.csv로 출력한다.
- `python -m experiments.trace_merge <녹음 폴더> <모델 폴더>`는 기존 전체 요청을 저장한 파일을 대상으로 STT 환경에서 실행한다. 모델 가중치와 추론 설정을 일치시켜 원문이 재현됐는지 확인한다. `python -m experiments.verify_long <녹음 폴더>`는 전체 요청과 분할 결과를 함께 보존한 65.6초 사례 전용 회귀 검사다. 한국어 기준 대본 reference.txt가 필요하다.

## 자동 검사

```sh
python -m unittest tests.test_voice_v2 tests.test_voice_capture
python -m tests.voice_ui_check
```

두 번째 검사는 마이크, TTS, OpenAI, STT 호출을 모의 처리하고 임시 SQLite에 대화 기록을 저장한다. 입력 오류, 응답 실패 후 재시도, 자막 확정, 10회 대화, 리포트와 기록 조회를 검증한다. 실제 마이크 품질이나 면접관의 평가 적합성을 측정하지 않는다.
