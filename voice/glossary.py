"""Build an interview-scoped spelling dictionary from resume and job text."""

import re
import unicodedata
from dataclasses import dataclass

# Match longer technical names first, even when they are outside the active glossary.
ALIASES = {
    "REST API": ("restapi", "레스트 API", "래스트 API", "래스트 에이피아이", "레스트 에이피아이"),
    "RESTful API": ("restfulapi", "레스트풀 API", "레스트풀 에이피아이"),
    "FastAPI": ("fast api", "패스트 API", "패스트 에이피아이", "페스트 API"),
    "PostgreSQL": ("postgres", "포스트그레스", "포스트 그레스", "포스트그레 에스큐엘"),
    "Redis": ("레디스", "래디스", "래 디스"),
    "Uvicorn": ("유비콘",),
    "SQL": ("에스큐엘", "에스 큐 엘"),
    "SQLAlchemy": ("sql alchemy", "에스큐엘알케미", "에스큐엘 알케미"),
    "N+1": ("엔 플러스 원", "n 플러스 원", "n플러스 원", "n-plus 원", "n-plus 1"),
    "Docker": ("도커",),
    "Kubernetes": ("쿠버네티스",),
    "Celery": ("셀러리",),
    "Alembic": ("알렘빅",),
    "QLoRA": ("큐로라", "큐 로라"),
    "LoRA": ("로라",),
    "RAG": ("래그", "알에이지"),
    "pgvector": ("피지벡터", "피지 벡터"),
    "JWT": ("제이더블유티",),
    "PyTorch": ("파이토치",),
    "GitHub": ("깃허브",),
    "Whisper": ("위스퍼",),
    "LangChain": ("랭체인",),
    "Django": ("장고",),
    "Flask": ("플라스크",),
    "Spring Boot": ("스프링 부트",),
    "Spring": ("스프링",),
    "Node.js": ("노드제이에스", "nodejs"),
    "Express.js": ("익스프레스제이에스", "expressjs"),
    "NestJS": ("네스트제이에스",),
    "GraphQL": ("그래프큐엘",),
    "gRPC": ("지알피씨",),
    "WebSocket": ("웹소켓",),
    "OAuth": ("오어스", "오오스"),
    "HTTP": ("에이치티티피",),
    "HTTPS": ("에이치티티피에스",),
    "JSON": ("제이슨",),
    "MSA": ("엠에스에이",),
    "MySQL": ("마이에스큐엘", "마이시퀄"),
    "MongoDB": ("몽고디비",),
    "MariaDB": ("마리아디비",),
    "SQLite": ("에스큐라이트",),
    "Oracle": ("오라클",),
    "Elasticsearch": ("엘라스틱서치",),
    "Kafka": ("카프카",),
    "RabbitMQ": ("래빗엠큐",),
    "DynamoDB": ("다이나모디비",),
    "NoSQL": ("노에스큐엘",),
    "ORM": ("오알엠",),
    "JPA": ("제이피에이",),
    "Hibernate": ("하이버네이트",),
    "Python": ("파이썬",),
    "JavaScript": ("자바스크립트",),
    "Java": ("자바",),
    "TypeScript": ("타입스크립트",),
    "C++": ("씨플러스플러스",),
    "C#": ("씨샵",),
    "Kotlin": ("코틀린",),
    "Rust": ("러스트",),
    "React": ("리액트",),
    "Vue.js": ("뷰제이에스", "vuejs"),
    "Next.js": ("넥스트제이에스", "nextjs"),
    "Angular": ("앵귤러",),
    "HTML": ("에이치티엠엘",),
    "CSS": ("씨에스에스",),
    "Redux": ("리덕스",),
    "Flutter": ("플러터",),
    "AWS": ("에이더블유에스",),
    "Azure": ("애저",),
    "GCP": ("지씨피",),
    "EC2": ("이씨투",),
    "S3": ("에스쓰리",),
    "Nginx": ("엔진엑스",),
    "Linux": ("리눅스",),
    "Ubuntu": ("우분투",),
    "Terraform": ("테라폼",),
    "Jenkins": ("젠킨스",),
    "Prometheus": ("프로메테우스",),
    "Grafana": ("그라파나",),
    "Git": ("깃",),
    "GitLab": ("깃랩",),
    "GitHub Actions": ("깃허브 액션", "깃허브 액션스"),
    "CI/CD": ("씨아이 씨디", "시아이 시디", "ci cd"),
    "Jira": ("지라",),
    "Slack": ("슬랙",),
    "TensorFlow": ("텐서플로우", "텐서플로"),
    "Hugging Face": ("허깅페이스",),
    "Transformers": ("트랜스포머스",),
    "OpenAI": ("오픈에이아이",),
    "LLM": ("엘엘엠",),
    "LangGraph": ("랭그래프",),
    "ChromaDB": ("크로마디비",),
    "FAISS": ("파이스",),
    "CUDA": ("쿠다",),
    "YOLO": ("욜로",),
    "OpenCV": ("오픈씨브이",),
    "OCR": ("오씨알",),
    "STT": ("에스티티",),
    "TTS": ("티티에스",),
    "BERT": ("버트",),
    "NumPy": ("넘파이",),
}


def key(text):
    return re.sub(r"\s+", "", text).casefold()


LOOKUP = {key(a): t for t, names in ALIASES.items() for a in (t, *names)}
SUFFIX = (
    r"(?:으로부터|에서는|으로는|으로|에서|에게|에도|이나|부터|까지|처럼|입니다|이고|라는|"
    r"이랑|하고|보다|에는|[은는이가을를과와에의로도만나])?"
)


# Preserve word boundaries and particles. Never convert LoRA inside QLoRA.
def spelling(word):
    if word.isascii():
        return re.escape(word)
    pieces = re.findall(r"[a-z0-9]+|.", key(word))
    return r"[ \t]*".join(re.escape(piece) for piece in pieces)


FORMS = {a.casefold() for t, names in ALIASES.items() for a in (t, *names)}
WORDS = "|".join(
    spelling(word).replace(r"\ ", r"[ \t]*") for word in sorted(FORMS, key=lambda w: (-len(w), w))
)
TOKEN = re.compile(r"(?<!\w)(?:" + WORDS + r")(?=" + SUFFIX + r"(?!\w))", re.I)
KOREAN = re.compile(r"(?<!\w)[가-힣]{1,15}(?!\w)")
PARTICLE = re.compile(SUFFIX + r"$")
REVIEW_ONLY = {
    "Spring",
    "Flask",
    "JSON",
    "Jira",
    "BERT",
    "FAISS",
    "Celery",
    "Git",
    "Django",
    "LoRA",
    "Rust",
    "YOLO",
    "Oracle",
    "Prometheus",
    "Slack",
}


def extract_terms(text):
    return frozenset(LOOKUP[key(m.group())] for m in TOKEN.finditer(text))


def decompose(text):
    return unicodedata.normalize("NFD", key(text))


def distance(a, b):
    previous = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        current = [i]
        for j, y in enumerate(b, 1):
            current.append(min(previous[j] + 1, current[-1] + 1, previous[j - 1] + (x != y)))
        previous = current
    return previous[-1]


PRONUNCIATIONS = {
    term: tuple(decompose(a) for a in aliases if re.fullmatch("[가-힣]+", key(a)))
    for term, aliases in ALIASES.items()
}


def near_terms(word):
    parts = decompose(word)
    scores = {}
    for term, aliases in PRONUNCIATIONS.items():
        for alias in aliases:
            limit = 1 if len(alias) < 8 else 2
            if abs(len(parts) - len(alias)) > limit or min(len(alias), len(parts)) < 4:
                continue
            if parts[0] != alias[0] and parts[-1] != alias[-1]:
                continue
            edits = distance(parts, alias)
            if edits <= limit:
                scores[term] = min(scores.get(term, 1), edits / max(len(alias), len(parts)))
    return sorted((score, t) for t, score in scores.items() if score <= 0.25)


# Only offer ambiguous transcriptions for explicit user review.
SPEECH_CUE = re.compile(
    r"음성\s*(?:인식|변환|전사)|받아쓰|받아적|자막|\bSTT(?![a-z])|"
    r"용어.{0,12}잘못\s*인식",
    re.I,
)
LISP_CUE = re.compile(
    r"(?<![a-z])(?:lisp|clojure|scheme|emacs)(?![a-z])|"
    r"프로그래밍|언어|함수형|매크로|컴파일|인터프리터|방언|괄호|구문|문법|코드|클로저|커먼|리스트|재귀",
    re.I,
)


def speech_context(text, match):
    left = re.split(r"[.!?。！？\n]", text[: match.start()])[-1]
    right = re.split(r"[.!?。！？\n]", text[match.end() :], maxsplit=1)[0]
    return not LISP_CUE.search(left + " " + right) and bool(
        SPEECH_CUE.search(left[-42:] + " " + right[:42])
    )


def suggestions(text, active):
    protected = [m.span() for m in TOKEN.finditer(text)]
    found = []
    for match in KOREAN.finditer(text):
        if any(a < match.end() and b > match.start() for a, b in protected):
            continue
        word = match.group()
        stem = PARTICLE.sub("", word)
        if stem == "리스프":
            if "Whisper" in active and speech_context(text, match):
                found.append(
                    dict(
                        start=match.start(),
                        end=match.start() + len(stem),
                        original=stem,
                        term="Whisper",
                        reason="음성 인식 문맥",
                    )
                )
            continue
        candidates = []
        for part in dict.fromkeys((word, stem)):
            if len(part) < 2 or part in {"출원", "추론", "출론", "주론"}:
                continue
            scores = near_terms(part)
            if not scores or scores[0][1] not in active:
                continue
            if len(scores) > 1 and scores[1][0] - scores[0][0] < 0.04:
                continue
            score, term = scores[0]
            candidates.append((score, term, part))
        if candidates:
            _, term, part = min(candidates)
            found.append(
                dict(start=match.start(), end=match.start() + len(part), original=part, term=term)
            )
    for match in TOKEN.finditer(text):
        term = LOOKUP[key(match.group())]
        if term in active and term in REVIEW_ONLY and re.search("[가-힣]", match.group()):
            found.append(dict(start=match.start(), end=match.end(), original=match.group(), term=term))
    return sorted(found, key=lambda item: item["start"])[:10]


@dataclass(frozen=True)
class Glossary:
    resume: frozenset[str]
    job: frozenset[str]

    @classmethod
    def extract(cls, resume_text, job_text=""):
        return cls(extract_terms(resume_text), extract_terms(job_text))

    def apply(self, transcript):
        active = self.resume | self.job
        changes = []

        def replace(match):
            original = match.group()
            term = LOOKUP[key(original)]
            if term not in active or original == term:
                return original
            if term in REVIEW_ONLY and re.search("[가-힣]", original):
                return original
            changes.append(dict(start=match.start(), end=match.end(), original=original, term=term))
            return term

        normalized = TOKEN.sub(replace, transcript)
        return dict(
            raw=transcript,
            normalized=normalized,
            changes=changes,
            suggestions=suggestions(normalized, active) if active else [],
        )
