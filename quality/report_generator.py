import json
import logging
from pathlib import Path
import pandas as pd

logger = logging.getLogger(__name__)


def save_json_report(results: list, file_path: Path) -> None:
    file_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        file_path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError as exc:
        logger.warning("JSON report not saved to %s: %s", file_path, exc)


def save_csv_report(results: list, file_path: Path) -> None:
    rows = []
    for result in results:
        rows.append({
            "case_id": result["case_id"],
            "category": result["category"],
            "model_type": result["model_type"],
            "question": result["question"],
            "expected_status": result["expected_status"],
            "actual_status": result["actual_status"],
            "expected_keyword": result["expected_keyword"],
            "answer": result["answer"],
            "status_pass": result["status_pass"],
            "keyword_pass": result["keyword_pass"],
            "result": result["result"],
        })
    try:
        pd.DataFrame(rows).to_csv(file_path, index=False, encoding="utf-8-sig")
    except OSError as exc:
        logger.warning("CSV report not saved to %s: %s", file_path, exc)


def save_markdown_report(results: list, file_path: Path) -> None:
    total = len(results)
    passed = sum(1 for r in results if r["result"] == "PASS")
    pass_rate = (passed / total * 100) if total else 0
    lines = [
        "# AI Agent API 테스트 결과 보고서",
        "",
        "## 1. 평가 목적",
        "FastAPI 기반 AI Agent의 주요 API 응답 상태와 기대 키워드 포함 여부를 자동 검증합니다.",
        "",
        "## 2. 요약 지표",
        f"- 총 테스트 건수: {total}",
        f"- PASS 건수: {passed}",
        f"- PASS 비율: {pass_rate:.1f}%",
        "",
        "## 3. 케이스별 결과",
        "| ID | 분류 | 모델 | 기대 상태 | 실제 상태 | 키워드 | 결과 |",
        "|---|---|---|---:|---:|---|---|",
    ]
    for r in results:
        lines.append(
            f"| {r['case_id']} | {r['category']} | {r['model_type']} | "
            f"{r['expected_status']} | {r['actual_status']} | {r['expected_keyword']} | {r['result']} |"
        )
    lines.extend(["", "## 4. 결론", "API 테스트 결과를 CSV·JSON·Markdown으로 저장해 회귀 테스트와 장애 대응 근거로 활용할 수 있습니다."])
    try:
        file_path.write_text("\n".join(lines), encoding="utf-8")
    except OSError as exc:
        logger.warning("Markdown report not saved to %s: %s", file_path, exc)
