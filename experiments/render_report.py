"""Render a standalone local report from public aggregate data (requires Markdown)."""

import csv
from pathlib import Path
import markdown

ROOT = Path("reports")
with (ROOT / "voice-results.csv").open(encoding="utf-8-sig") as src:
    data = list(csv.DictReader(src))


def micro(prefix, method):
    rows = [r for r in data if r["case"].startswith(prefix) and r["method"] == method]
    return 100 * sum(int(r["errors"]) for r in rows) / sum(int(r["chars"]) for r in rows)


chart = [
    """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 970 452" width="970" height="452" role="img" aria-labelledby="title">
<title id="title">입력 그룹별 문자 오류율. 짧은 답변은 분할하면 오류가 늘었다.</title>
<rect width="970" height="452" rx="18" fill="#102638"/>
<g font-family="Malgun Gothic,Apple SD Gothic Neo,sans-serif" fill="#fcfeff">
<text x="34" y="48" font-size="23" font-weight="700">같은 음성에서 분할 방식만 바꾼 결과</text>
<text x="34" y="80" font-size="16" fill="#b9cfdd">문자 오류율 (CER)  ·  낮을수록 정확</text>
<rect x="636" y="35" width="18" height="12" fill="#a2b9d1"/><text x="664" y="48" font-size="16">기존</text>
<rect x="746" y="35" width="18" height="12" fill="#5ce3c6"/><text x="774" y="48" font-size="16">저음량 지점 분할</text>"""
]
for value in (0, 5, 10, 15, 20):
    x = 270 + value * 29
    chart.append(
        f'<path d="M{x} 110V407" stroke="#31495e"/><text x="{x}" y="433" font-size="15" fill="#b9cfdd" text-anchor="middle">{value}%</text>'
    )
for idx, (label, prefix) in enumerate(
    [
        ("실제 답변 연결  ·  10개", "mix"),
        ("합성 문장 연결  ·  6개", "tts"),
        ("연속 합성 답변  ·  8개", "fresh"),
        ("별도 합성 검증  ·  6개", "holdout"),
        ("짧은 실제 답변  ·  5개", "short"),
    ]
):
    y = 114 + idx * 60
    chart.append(f'<text x="34" y="{y + 26}" font-size="17">{label}</text>')
    for j, (method, color) in enumerate([("full", "#a2b9d1"), ("quiet", "#5ce3c6")]):
        val = micro(prefix, method)
        w = val * 29
        yy = y + j * 21
        chart.append(
            f'<rect x="270" y="{yy}" width="{w:.2f}" height="14" rx="3" fill="{color}"/><text x="{282 + w:.2f}" y="{yy + 13}" fill="{color}" font-size="16" font-weight="700">{val:.2f}%</text>'
        )
svg = "".join(chart) + "</g></svg>"
(ROOT / "voice-study.svg").write_text(svg, "utf8")
doc = markdown.markdown((ROOT / "voice-study.md").read_text("utf8"), extensions=["tables"])
a = doc.index("<img ")
b = doc.index("/>", a)
doc = doc[:a] + svg + doc[b + 2 :]
style = """*{box-sizing:border-box}body{background:#eff4f6;color:#162f40;margin:0;font:16px/1.78 'Malgun Gothic',sans-serif;word-break:keep-all}main{max-width:985px;background:white;margin:25px auto;padding:5vw 6%;border-top:7px solid #11786d}h1{font-size:clamp(26px,4vw,38px);line-height:1.35;letter-spacing:-1.4px;margin:0}h1+p{color:#127567;font-size:14px}h2{font-size:23px;margin:40px 0 12px;line-height:1.4;border-top:1px solid #c5d6da;padding-top:26px}svg{width:100%;height:auto;margin:12px 0}table{border-collapse:collapse;width:100%;font-size:14px;line-height:1.6}td,th{padding:10px 12px;border-bottom:1px solid #cbdbdf;text-align:left}th{background:#e4f4ee;color:#124c44}td:first-child{font-weight:bold}td[style]{font-variant-numeric:tabular-nums}li{margin-bottom:10px}strong{color:#066963}summary{cursor:pointer;font-weight:bold;color:#146b65}details{margin-top:32px}details table{margin-top:14px}small{color:#456374}@media(max-width:620px){main{margin:0;padding:24px 12px}table{font-size:12px}td,th{padding:6px 3px}body{font-size:15px;word-break:normal}}@media print{main{padding:0;margin:0}body{font-size:11pt;background:white}table,svg,tr{break-inside:avoid}h2{break-after:avoid}details{display:none}}"""
rows = []
for r in data:
    if r["case"].startswith("pad") or r["method"] != "full":
        continue
    q = next(t for t in data if t["case"] == r["case"] and t["method"] == "quiet")
    rows.append(
        f"<tr><td>{r['case']}</td><td>{float(r['duration_s']):.1f}초</td><td>{r['chars']}</td><td>{r['errors']}</td><td>{q['errors']}</td><td>{int(q['errors']) - int(r['errors']):+}</td></tr>"
    )
detail = (
    "<details><summary>입력 35개의 개별 결과 보기</summary><small>음수는 오류 감소, 양수는 오류 증가입니다. 짧은 답변은 비교용으로만 분할했습니다.</small><table><tr><th>사례</th><th>길이</th><th>기준 글자</th><th>기존 오류</th><th>분할 오류</th><th>변화</th></tr>"
    + "".join(rows)
    + "</table></details>"
)
html = (
    '<!DOCTYPE html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AI Career Assistant · 긴 답변 누락 개선</title><style>'
    + style
    + "</style><main>"
    + doc
    + detail
    + "</main></html>"
)
(ROOT / "voice-study.html").write_text(html, "utf8")
