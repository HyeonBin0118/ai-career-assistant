# AI Career Assistant

![Python](https://img.shields.io/badge/Python_3.11-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-D71F00?style=flat-square&logo=sqlalchemy&logoColor=white)
![Alembic](https://img.shields.io/badge/Alembic-6BA539?style=flat-square&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL_16-4169E1?style=flat-square&logo=postgresql&logoColor=white)
![Redis](https://img.shields.io/badge/Redis_7-DC382D?style=flat-square&logo=redis&logoColor=white)
![Celery](https://img.shields.io/badge/Celery-37814A?style=flat-square&logo=celery&logoColor=white)
![JWT](https://img.shields.io/badge/JWT-000000?style=flat-square&logo=jsonwebtokens&logoColor=white)
![Docker](https://img.shields.io/badge/Docker_Compose-2496ED?style=flat-square&logo=docker&logoColor=white)
![Whisper](https://img.shields.io/badge/Whisper-412991?style=flat-square&logo=openai&logoColor=white)
![Edge-TTS](https://img.shields.io/badge/Edge--TTS-0078D4?style=flat-square&logo=microsoft&logoColor=white)
![GPT](https://img.shields.io/badge/GPT--4o--mini-412991?style=flat-square&logo=openai&logoColor=white)
![Pytest](https://img.shields.io/badge/Pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?style=flat-square&logo=githubactions&logoColor=white)
![AWS](https://img.shields.io/badge/AWS_EC2-FF9900?style=flat-square&logo=amazonaws&logoColor=white)

채용공고 분석부터 자소서 작성, 면접 연습, 음성 대화형 면접까지 한 세션에서 완결되는 AI 취업 지원 플랫폼.

[Job Agent 시리즈](https://github.com/HyeonBin0118/job-agent-v3)와 [Mock Interview AI](https://github.com/HyeonBin0118/mock-interview-ai)를 하나의 백엔드로 통합하면서 FastAPI + 비동기 처리 구조로 재설계한 프로젝트.

### 한국어 개발자 면접에 맞춘 Whisper 모델 선택

[Whisper V1~V6 비교 실험](https://github.com/HyeonBin0118/interview-stt)에서 직접 녹음한 36문장으로 학습한 **V2**를 대화형 면접의 기본 모델로 선택했습니다. 한 화자의 개발 문장 18개에서 목표 용어 적중 수가 5개에서 18개로 늘었고 별도 면접 답변 5개에서 문자 오류율이 9.42%에서 6.54%로 낮아졌습니다. 합성 음성을 추가한 V4~V6는 면접 답변에서 V2와 한 글자 이내의 차이를 보였습니다.

### 음성 면접에서 답변의 핵심이 사라지는 문제

65.6초짜리 답변에서 데이터베이스 설계 과정이 사라져, 구간별 디코더 출력과 병합된 자막을 대조했습니다. 30초를 넘는 음성만 저음량 지점에서 나눠 인식하도록 변경했습니다. 짧은 실제 답변 5개에서는 구간 분할이 오히려 문자 오류를 늘려 기존 경로를 유지했습니다.

| 비교 대상 | 기존 CER | 저음량 분할 CER |
|---|---:|---:|
| 긴 입력 24개 · 실제 녹음 재조합 10개와 합성 14개 | 15.01% | 5.60% |
| 별도 합성 답변 6개 · 57~64초 | 6.11% | 1.93% |

별도 검증에서 두 답변의 큰 누락이 줄었고 세 답변은 동일했으며 하나는 오류가 한 글자 늘었습니다. 실제 화자는 한 명으로 다른 화자에 대한 일반화는 추가 검증이 필요합니다.

[원인 분석과 실험 보고서](reports/voice-study.md) · [입력별 측정값](reports/voice-results.csv) · [실행 및 재현 방법](experiments/README.md)

![발화 길이 및 구성별 문자 오류율](reports/voice-study.svg)

<details>
<summary>같은 녹음에서 빠졌던 답변을 구간별로 확인한 화면</summary>

31.9~49.8초에 답변별 평가가 필요했던 이유가 보인다. 전체 인식 원문에서는 이 설명이 사라졌다. 구간별 결과에도 기술명 일부가 깨져 있어 사용자 확인이 필요하다.

![구간별 자막과 최초 원문 비교](reports/long-audio-chunk-comparison.png)

</details>

기술 의사결정 상세: [TECH_DECISIONS](https://github.com/HyeonBin0118/ai-career-assistant-notes)

---

## 라이브 데모

| 항목 | 링크 |
|---|---|
| Streamlit UI | http://43.200.8.205:8501 |
| API 문서 (Swagger) | http://43.200.8.205:8000/docs |

배포 버전에는 자소서 작성과 면접 연습 기능이 포함되어 있습니다. 음성 대화형 면접은 마이크/스피커가 필요한 로컬 전용 기능이라 서버 환경에서는 제외했고, 시연은 아래 데모 영상을 참고해주세요.

## 데모 영상

[![데모 영상](https://img.youtube.com/vi/gNBGeOUz5qk/0.jpg)](https://youtu.be/gNBGeOUz5qk)

---

## 핵심 성과

| 항목 | 결과 |
|---|---|
| Redis 캐싱 적용 | 34.5초 → 25.7초 (25% 단축) |
| Celery 비동기 처리 | 30초+ → 2.1초 (93% 단축) |
| 평가 일관성 (temp=0) | 표준편차 0 (결정론적 동작 확인) |
| 답변 변별력 | 좋은 답 15점 / 나쁜 답 7점 |
| 음성 면접 꼬리질문 | 답변 키워드 기반 실시간 후속 질문 생성 |
| 인증/배포 | JWT 기반 사용자 인증 + GitHub Actions CI/CD |

---

## 주요 기능

| 기능 | 설명 |
|---|---|
| 회원가입/로그인 | JWT 토큰 기반 인증, 사용자별 면접 기록 격리 |
| 자소서 작성 | 채용공고 URL + 이력서 → 맞춤형 자소서 생성 및 품질 평가 |
| 면접 연습 | 공고 기반 질문 8개 + 텍스트 답변 + 항목별 점수 |
| 음성 대화형 면접 | 면접관 AI와 실시간 음성 대화 + 꼬리질문 + 최종 리포트 |
| 연습 기록 | 모든 세션 DB 저장, 과거 기록 조회 |

---

## 시스템 아키텍처

```
[Streamlit UI]
│  로그인 → JWT 토큰 발급 → 모든 API 호출에 Bearer 토큰 첨부
│
▼
[Edge-TTS] ← [GPT-4o-mini] ←── [FastAPI] ──────► [PostgreSQL]
꼬리질문 생성         │               (users / sessions / questions
                      │                / answers / evaluations)
                      │
                      ├──────► [Redis]
[Whisper STT] → 음성 인식    │    (캐시 + 메시지 브로커)
                      │        │
                      │        ▼
                      │   [Celery Worker]
                      │   (Whisper 음성 변환)
                      │        │
                      └──────► [OpenAI API] ◄┘
```

- **API 서버**: FastAPI (uvicorn)
- **통합 UI**: Streamlit
- **인증**: JWT (python-jose) + bcrypt 해시
- **DB**: PostgreSQL (5개 테이블)
- **캐시 + 메시지 브로커**: Redis 단일 인스턴스
- **비동기 워커**: Celery
- **컨테이너**: Docker Compose
- **배포**: AWS EC2 + GitHub Actions CI/CD

---

## 프로젝트 구조

```
ai-career-assistant/
├── .github/workflows/
│   ├── ci.yml                 # push 시 pytest 자동 실행
│   └── cd.yml                 # push 시 EC2 자동 배포
├── streamlit_app.py           # 로컬 통합 UI (음성 면접 포함)
├── streamlit_app_deploy.py    # 배포 UI (로그인 + 텍스트 면접/자소서)
├── app/
│   ├── api/v1/
│   │   ├── auth.py            # 회원가입/로그인/내 정보
│   │   ├── sessions.py        # 면접 세션 엔드포인트
│   │   ├── answers.py         # 답변 및 평가
│   │   └── cover_letter.py    # 자소서 생성/평가
│   ├── core/config.py
│   ├── services/
│   │   ├── interview.py       # 크롤링, 질문/자소서 생성
│   │   ├── evaluation.py      # GPT 평가 로직
│   │   └── cache.py           # Redis 캐싱
│   ├── auth.py                # JWT 토큰 발급/검증, 비밀번호 해싱
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   └── main.py
├── voice/
│   ├── recorder.py            # 마이크 녹음 + silence detection
│   ├── stt.py                 # Whisper STT
│   └── tts.py                 # Edge-TTS
├── alembic/                   # DB 마이그레이션
├── evaluation/                # 정량 평가 스크립트
├── tests/
├── docker-compose.yml
└── requirements.txt
```

---

## DB 모델

```
User ─┐
      │
      ▼
InterviewSession → Question → Answer → EvaluationResult
(공고 + 이력서)    (질문 8개)  (텍스트/음성)  (GPT 평가)
```

개인 PC용 음성 면접은 별도 SQLite 파일에 질문과 답변, 총점과 총평을 저장합니다. 이 실행 모드에서는 회원별로 기록이 분리되지 않습니다. 상세 리포트는 종료 화면에서 내려받을 수 있습니다.

---

## 사용 흐름

**[로그인]**
```
이메일 + 비밀번호 입력 → JWT 토큰 발급 → 이후 모든 API 호출에 자동 첨부
```

**[자소서 작성]**
```
채용공고 URL + 이력서 입력
→ 공고 크롤링 + 분석 (Redis 캐싱)
→ 맞춤형 자소서 생성
→ 구체성/직무연관성/구조 품질 평가
→ 면접 연습으로 연결
```

**[면접 연습]**
```
공고 + 이력서 기반 질문 8개 생성
→ 텍스트로 답변 입력
→ 논리성/구체성 항목별 점수 + 피드백 + 모범 답안
→ 면접 완료 리포트
```

**[음성 대화형 면접]**
```
이름/직무 입력 (+ 선택: 채용공고 URL)
→ 면접관 음성 질문 (Edge-TTS)
→ 마이크 답변 → 로컬 Whisper V2 → 기술 용어 교정 및 자막 확인 → 꼬리질문 생성
→ 10턴 반복 후 항목별 평가 리포트
→ 대화 기록 DB 저장
```

모든 연습 기록은 PostgreSQL에 사용자별로 저장되어 재조회 가능합니다.

---

## 주요 화면

| | |
|---|---|
| ![로그인](images/login.png) | ![홈](images/home.png) |
| 로그인/회원가입 | 홈 화면 |
| ![자소서 입력](images/cover_input.png) | ![자소서 결과](images/cover_result.png) |
| 자소서 입력 | 자소서 생성 결과 |
| ![자소서 평가](images/cover_eval.png) | ![면접 질문](images/interview_question.png) |
| 자소서 품질 평가 | 면접 질문 진행 |
| ![답변 피드백](images/interview_feedback.png) | ![면접 리포트](images/interview_report.png) |
| 답변 피드백 | 면접 완료 리포트 |
| ![음성 면접](images/voice_interview.png) | ![음성 리포트](images/voice_report.png) |
| 음성 대화형 면접 | 음성 면접 평가 리포트 |
| ![연습 기록](images/history.png) | |
| 연습 기록 조회 | |

---

## 기술 의사결정

| 기술 | 선택 이유 |
|---|---|
| FastAPI | Whisper/GPT 호출이 I/O bound → async 네이티브 지원, Swagger 자동 생성 |
| Streamlit | UI와 API 역할 분리 + 빠른 프로토타이핑 |
| JWT (python-jose) | 세션 기반 대비 서버 stateless, 토큰 자체에 사용자 정보 포함 |
| bcrypt | 비밀번호 단방향 해싱. salt 자동 처리 |
| Edge-TTS | 무료 + 한국어 음질 자연스러움. OpenAI TTS 대비 비용 0 |
| PostgreSQL | JSONB 지원, ACID 트랜잭션, 관계형 데이터에 적합 |
| SQLAlchemy (동기) | 병목은 DB가 아닌 Whisper(20초). 스레드풀로 동시성 확보, 복잡도 최소화 |
| Redis | 캐시 + Celery 브로커 1인 2역. 인프라 추가 없이 두 역할 처리 |
| Celery | BackgroundTasks와 달리 워커 스케일 아웃 가능, 작업 유실 없음 |
| GPT-4o-mini | 세션당 호출 10회+. GPT-4 대비 60배 저렴하면서 구조화 작업에 충분 |
| Docker Compose | 5개 서비스를 한 명령(`docker-compose up`)으로 재현 |
| GitHub Actions | push 시 자동 테스트 + EC2 자동 배포. 수동 배포 실수 방지 |

---

## 정량 평가

### 1. Redis 캐싱 효과

| 단계 | 캐시 적용 전 | 캐시 적용 후 |
|---|---|---|
| 크롤링 + 공고 분석 | 6,538ms | 0ms |
| 이력서 매칭 | 5,138ms | 4,483ms |
| 질문 생성 | 22,829ms | 21,254ms |
| **전체** | **34,514ms** | **25,737ms** |

캐싱으로 약 8,800ms (25%) 단축. 질문 생성이 전체의 65% 이상을 차지하는 병목으로 측정되었지만, 이력서×공고 조합마다 결과가 달라야 해서 캐싱 대상에서 제외.

### 2. 답변 평가 일관성 (temperature=0, n=10)

| 답변 품질 | 평균 점수 | 표준편차 |
|---|---|---|
| 좋은 답변 (구체적 수치 + 프로젝트) | 15.0 | 0.0 |
| 보통 답변 (관련 있지만 추상적) | 12.0 | 0.0 |
| 나쁜 답변 (질문과 무관) | 7.0 | 0.0 |

temperature=0 환경에서 평가가 결정론적으로 작동함을 확인. 같은 입력에 항상 같은 점수를 반환.

### 3. Celery 비동기 처리 성능 (n=5)

| 측정 항목 | 결과 |
|---|---|
| 즉시 응답 평균 | 2.091초 |
| 즉시 응답 최소 | 2.070초 |
| 즉시 응답 최대 | 2.138초 |
| 기존 동기 처리 | 30초+ |

Celery 워커가 백그라운드에서 Whisper 변환을 처리하도록 분리. 서버는 파일 접수 즉시 응답하고, 프론트엔드가 0.5초 간격으로 완료 여부를 폴링하는 구조.

### 4. Rubric 기반 평가 세분화 실험 (temperature=0.3, n=10)

**가설**: 평가 항목을 세분화(3항목 → 4항목)하면 GPT 평가 일관성(표준편차)이 낮아질 것이다.

| 답변 품질 | 기존 총점 (3항목) | 세분화 총점 (4항목) | 기존 표준편차 | 세분화 표준편차 |
|---|---|---|---|---|
| 좋은 답변 (구체적 수치 + 프로젝트) | 15.0 | 20.0 | 0.0 | 0.0 |
| 보통 답변 (관련 있지만 추상적) | 12.0 | 17.0 | 0.0 | 0.0 |
| 나쁜 답변 (질문과 무관) | 7.0 | 8.0 | 0.0 | 0.0 |

**결과**: 가설 기각. 항목 세분화 후에도 표준편차 0.0 유지 — 일관성 손실 없음.

**추가 발견**: 세분화 방식에서 좋은 답변과 나쁜 답변의 점수 격차가 기존 8점에서 12점으로 확대. 항목 세분화가 변별력 향상에도 기여함을 확인.

---

## 트러블슈팅 기록

### bcrypt와 passlib 버전 충돌

EC2에 JWT 인증을 처음 배포한 직후 회원가입 요청이 500 에러로 실패. 로그 확인 결과 `bcrypt 5.0.0`이 passlib 내부 호환성 검사 단계에서 `password cannot be longer than 72 bytes` 예외를 던짐. passlib 1.7.4가 bcrypt 5.x의 변경된 동작을 따라가지 못한 것이 원인.

`bcrypt==4.0.1`로 다운그레이드해서 해결. 라이브러리 의존성 핀(pinning)의 중요성을 체감한 사례.

### CI 환경에서 voice 테스트 실패

`test_voice_save.py`가 모듈 최상단에서 `requests.post()`로 실제 서버에 요청을 보내는 구조였음. GitHub Actions에는 FastAPI 서버가 떠있지 않아 pytest 수집 단계에서부터 실패.

서버 가용성을 체크해 CI 환경에서는 자동으로 스킵하도록 수정.

```python
@pytest.mark.skipif(not is_server_running(), reason="서버 미실행 (CI 환경 스킵)")
def test_voice_save():
    ...
```

---

## 설치 및 실행

```bash
# 1. 레포 클론
git clone https://github.com/HyeonBin0118/ai-career-assistant.git
cd ai-career-assistant

# 2. 가상환경 설정
conda create -n mock_interview python=3.11
conda activate mock_interview
pip install -r requirements.txt

# 3. 환경변수 설정
cp .env.example .env
# .env 파일에서 OPENAI_API_KEY 입력
# DATABASE_URL: Docker 내부 → @db / 로컬 실행 → @localhost

# 4. Docker Compose 실행
docker-compose up -d

# 5. DB 마이그레이션
alembic upgrade head

# 6. 음성 면접 추가 패키지 설치 (로컬 전용)
pip install edge-tts sounddevice soundfile openai-whisper

# 7. Streamlit 앱 실행
streamlit run streamlit_app.py
```

테스트:
```bash
pytest
```

정량 평가:
```bash
python evaluation/eval_consistency.py
python evaluation/eval_prompt_compare.py
python evaluation/eval_async_performance.py
python evaluation/eval_rubric.py
```

---

## CI/CD

`.github/workflows/ci.yml` — main 브랜치에 push할 때마다 PostgreSQL/Redis 서비스 컨테이너를 띄우고 pytest 실행. 단순 유닛 테스트가 아닌 실제 DB/캐시 연동까지 포함한 통합 테스트.

`.github/workflows/cd.yml` — 테스트 통과 시 SSH로 EC2에 접속해 git pull + docker compose 재시작. 배포 자동화로 수동 SSH 작업과 휴먼 에러를 제거.

---

## 개발 환경

- OS: Windows 10
- Python: 3.11 (Anaconda)
- 컨테이너: Docker Compose
- 배포: AWS EC2 (Ubuntu)

---

## 한계 인정

**GPT 평가의 한계** — 평가자도 GPT, 생성자도 GPT인 구조이므로 자기 평가에 관대해질 가능성이 있습니다. 답변 품질별로 점수 차이는 명확하지만(좋은 답 15점 vs 나쁜 답 7점), 절대적인 평가 신뢰도는 사람 평가와의 교차 검증이 필요합니다. 이 한계를 인지한 상태에서 첫 버전을 우선 완성하고, Human Evaluation을 향후 개선 과제로 두었습니다.

**JWT secret key 관리** — 현재 secret key가 코드에 하드코딩되어 있습니다. 운영 환경에서는 환경변수로 분리하고 정기적으로 교체하는 절차가 필요합니다.

---

## 향후 개선 과제

1. **JWT secret key 환경변수 분리** — 운영 환경 보안 강화
2. **블루투스 마이크 호환성 개선** — 에어팟 등 입력 장치의 silence detection 안정화
3. **WebSocket 기반 실시간 진행률 전송** — 현재 0.5초 폴링 방식을 서버 푸시로 전환
4. **Human Evaluation 실험** — 실제 면접관 평가와 GPT 평가의 상관계수 측정

---

## 관련 프로젝트

- [Mock Interview AI](https://github.com/HyeonBin0118/mock-interview-ai) — 이 프로젝트의 출발점 (음성 평가 파이프라인)
- [Job Agent v3](https://github.com/HyeonBin0118/job-agent-v3) — 채용공고 분석 + 자소서 생성

---

License: MIT
