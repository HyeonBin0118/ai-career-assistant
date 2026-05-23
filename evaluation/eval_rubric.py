"""
평가 항목 세분화 실험 (Rubric-based Evaluation)

가설: 평가 항목을 세분화(3항목 → 4항목)하면 GPT 평가 일관성(표준편차)이 낮아질 것이다.

기존 방식: logic_score + specificity_score + time_score
개선 방식: relevance_score + specificity_score + logic_structure_score + time_score

측정: 각 항목별 표준편차 + 총점 표준편차 비교 (n=10, temperature=0.3)
"""

import json
import os
import statistics
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

QUESTION = "Redis를 사용한 경험에 대해 설명해 주세요."
DURATION = 90.0
TIME_SCORE = 5  # 90초 → 5점 (60~120초 구간)

TEST_ANSWERS = {
    "좋은 답변": (
        "Mock Interview AI 프로젝트에서 Redis를 캐싱 용도로 활용했습니다. "
        "채용공고 URL을 키로 하고 크롤링+GPT 분석 결과를 값으로 저장해 TTL을 1시간으로 설정했습니다. "
        "동일 공고 재요청 시 크롤링 6,538ms가 제거되어 전체 응답시간이 34초에서 25초로 약 25% 단축됐습니다. "
        "Redis의 String 타입에 JSON 직렬화해서 저장했고, Docker Compose로 로컬 환경을 구성해 개발했습니다."
    ),
    "보통 답변": (
        "Redis는 캐싱 용도로 사용해봤습니다. "
        "자주 조회되는 데이터를 Redis에 저장해두면 데이터베이스 부하를 줄일 수 있습니다. "
        "TTL을 설정해서 일정 시간이 지나면 자동으로 삭제되도록 했습니다."
    ),
    "나쁜 답변": (
        "저는 팀워크를 중요하게 생각합니다. "
        "프로젝트에서 팀원들과 소통하며 협업하는 것을 즐깁니다. "
        "어려운 상황에서도 포기하지 않고 끝까지 해결하려는 자세를 가지고 있습니다."
    ),
}


# ──────────────────────────────────────────
# 기존 방식: 3항목 (logic + specificity + time)
# ──────────────────────────────────────────

def evaluate_original(question: str, answer: str) -> dict:
    """기존 평가 프롬프트 — logic_score + specificity_score + time_score"""
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": f"""
면접 질문과 답변을 평가해줘.

**중요: 답변이 질문의 의도와 무관하거나 엉뚱한 내용이면 logic_score를 1점으로 준다.**

평가 기준:
- logic_score: 논리성 (1~5)
  * 1점: 질문과 전혀 무관한 답변
  * 3점: 질문에 답하고 있으나 근거가 부족함
  * 5점: 질문 의도를 완벽히 파악하고 명확한 근거와 함께 답변
- specificity_score: 구체성 (1~5)
  * 1점: 구체적 사례/수치/기술명 전혀 없음
  * 3점: 일부 구체적 내용 포함
  * 5점: 구체적 수치, 사례, 기술명 풍부하게 포함
- total_score: logic_score + specificity_score + {TIME_SCORE}

질문: {question}
답변: {answer}

JSON만 반환해. time_score는 반드시 {TIME_SCORE}으로 고정해.
"""}],
        temperature=0.3,
    )
    raw = response.choices[0].message.content.replace("```json", "").replace("```", "").strip()
    data = json.loads(raw)
    data["time_score"] = TIME_SCORE
    data["total_score"] = data.get("logic_score", 0) + data.get("specificity_score", 0) + TIME_SCORE
    return data


# ──────────────────────────────────────────
# 개선 방식: 4항목 (relevance + specificity + logic_structure + time)
# ──────────────────────────────────────────

def evaluate_rubric(question: str, answer: str) -> dict:
    """세분화된 Rubric 평가 프롬프트"""
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": f"""
면접 질문과 답변을 4가지 항목으로 평가해줘.

**중요: 답변이 질문과 전혀 무관하면 relevance_score를 1점으로 준다.**

평가 기준:
- relevance_score: 질문 연관성 (1~5)
  * 1점: 질문과 전혀 무관한 내용
  * 3점: 질문에 답하고 있으나 핵심을 일부 벗어남
  * 5점: 질문 의도를 정확히 파악하고 직접적으로 답변

- specificity_score: 구체성 (1~5)
  * 1점: 추상적인 설명만 있고 사례/수치/기술명 없음
  * 3점: 일부 구체적 내용 포함
  * 5점: 프로젝트 사례, 수치, 기술명이 풍부하게 포함

- logic_structure_score: 논리 구조 (1~5)
  * 1점: 두서없이 나열되어 이해하기 어려움
  * 3점: 흐름은 있으나 인과관계나 결론이 불명확
  * 5점: 문제-해결-결과 구조가 명확하고 인과관계가 분명

- total_score: relevance_score + specificity_score + logic_structure_score + {TIME_SCORE}

질문: {question}
답변: {answer}

JSON만 반환해. time_score는 반드시 {TIME_SCORE}으로 고정해.
"""}],
        temperature=0.3,
    )
    raw = response.choices[0].message.content.replace("```json", "").replace("```", "").strip()
    data = json.loads(raw)
    data["time_score"] = TIME_SCORE
    data["total_score"] = (
        data.get("relevance_score", 0)
        + data.get("specificity_score", 0)
        + data.get("logic_structure_score", 0)
        + TIME_SCORE
    )
    return data


# ──────────────────────────────────────────
# 일관성 측정
# ──────────────────────────────────────────

def measure_consistency(eval_fn, label: str, n: int = 10) -> dict:
    """평가 함수의 일관성을 n회 반복 측정"""
    print(f"\n[{label}] 일관성 측정 중 (n={n})")
    results = {}

    for answer_type, answer_text in TEST_ANSWERS.items():
        print(f"  {answer_type} ", end="", flush=True)
        scores = []

        for _ in range(n):
            try:
                result = eval_fn(QUESTION, answer_text)
                scores.append(result["total_score"])
                print(".", end="", flush=True)
            except Exception as e:
                print(f"X({e})", end="", flush=True)

        print()
        avg = statistics.mean(scores)
        std = statistics.stdev(scores) if len(scores) > 1 else 0.0
        results[answer_type] = {
            "scores": scores,
            "avg": round(avg, 2),
            "std": round(std, 2),
            "min": min(scores),
            "max": max(scores),
        }

    return results


def print_consistency_table(results: dict, label: str):
    print(f"\n=== {label} 결과 ===")
    print(f"{'답변 유형':<12} {'평균':>6} {'표준편차':>8} {'최소':>6} {'최대':>6}")
    print("-" * 50)
    for answer_type, data in results.items():
        consistency = (
            "✅ 높음" if data["std"] <= 0.5
            else "⚠️ 보통" if data["std"] <= 1.0
            else "❌ 낮음"
        )
        print(
            f"{answer_type:<12} {data['avg']:>6} {data['std']:>8} "
            f"{data['min']:>6} {data['max']:>6}  {consistency}"
        )


def print_comparison(original: dict, rubric: dict):
    print("\n=== 기존 vs 세분화 항목 비교 ===")
    print(f"{'답변 유형':<12} {'기존 표준편차':>14} {'세분화 표준편차':>16} {'변화':>8}")
    print("-" * 55)
    for answer_type in TEST_ANSWERS:
        orig_std = original[answer_type]["std"]
        rubric_std = rubric[answer_type]["std"]
        diff = rubric_std - orig_std
        diff_str = f"+{diff:.2f}" if diff > 0 else f"{diff:.2f}"
        trend = "↑ 일관성 감소" if diff > 0 else ("↓ 일관성 향상" if diff < 0 else "→ 동일")
        print(f"{answer_type:<12} {orig_std:>14} {rubric_std:>16} {diff_str:>8}  {trend}")


# ──────────────────────────────────────────
# 메인
# ──────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 60)
    print("Rubric 기반 평가 세분화 실험")
    print("가설: 항목 세분화 시 GPT 평가 일관성(표준편차)이 낮아진다")
    print("=" * 60)

    N = 10

    original_results = measure_consistency(evaluate_original, "기존 방식 (3항목)", n=N)
    rubric_results = measure_consistency(evaluate_rubric, "세분화 방식 (4항목)", n=N)

    print_consistency_table(original_results, "기존 방식 (3항목)")
    print_consistency_table(rubric_results, "세분화 방식 (4항목)")
    print_comparison(original_results, rubric_results)

    # 결과 저장
    output = {
        "hypothesis": "평가 항목 세분화(3→4항목) 시 GPT 평가 일관성(표준편차)이 낮아질 것이다",
        "n": N,
        "temperature": 0.3,
        "original": original_results,
        "rubric": rubric_results,
    }
    with open("eval_rubric_results.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print("\n결과 저장: evaluation/eval_rubric_results.json")