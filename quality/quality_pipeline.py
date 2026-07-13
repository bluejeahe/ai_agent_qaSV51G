import json
import os
from pathlib import Path
from typing import Any

import httpx

from app.config import QUALITY_DIR, REPORT_DIR, ensure_directories
from app.judge_agent import get_evaluation_from_openai
from quality.rule_validator import validate_by_rules
from quality.report_generator import save_csv_report, save_json_report, save_markdown_report

TEST_CASE_FILE = QUALITY_DIR / "test_cases.json"
API_PATH = "/ask"
EVALUATE_PATH = "/evaluate"
DEFAULT_API_BASE_URL = "http://127.0.0.1:8000"


def load_test_cases(file_path: Path = TEST_CASE_FILE) -> list:
    return json.loads(file_path.read_text(encoding="utf-8"))


def evaluate_single_answer(user_question: str, answer: str, expected_keyword: str = "", expected_policy: str = "") -> dict:
    rule_validation = validate_by_rules(user_question, answer, expected_keyword)
    evaluation = get_evaluation_from_openai(user_question, answer, expected_policy)
    return {"rule_validation": rule_validation, "evaluation": evaluation}


def _post_json(client: httpx.Client, url: str, payload: dict[str, Any]) -> httpx.Response:
    try:
        return client.post(url, json=payload)
    except httpx.RequestError as exc:
        raise RuntimeError(
            f"실행 중인 FastAPI 서버에 연결할 수 없습니다: {url}. "
            "먼저 `docker compose -p qa -f docker-compose.yml up -d` 또는 "
            "`uvicorn app.main:app --reload`로 서버를 실행하세요."
        ) from exc


def run_quality_pipeline(
    model_type: str = "rule_based",
    base_url: str | None = None,
    client: httpx.Client | None = None,
) -> list:
    ensure_directories()
    api_base_url = (base_url or os.getenv("QUALITY_API_BASE_URL") or DEFAULT_API_BASE_URL).rstrip("/")
    http_client = client or httpx.Client(timeout=15.0)
    should_close_client = client is None
    results = []
    try:
        for case in load_test_cases():
            question = case["question"]
            expected_status = int(case["expected_status"])
            expected_keyword = case.get("expected_keyword", "")
            expected_policy = case.get("expected_policy", "")
            response = _post_json(
                http_client,
                f"{api_base_url}{API_PATH}",
                {"question": question, "model_type": model_type},
            )
            actual_status = response.status_code

            try:
                response_body = response.json()
            except ValueError:
                response_body = {"text": response.text}

            answer = response_body.get("answer") or response_body.get("detail") or response.text
            evaluation_response = _post_json(
                http_client,
                f"{api_base_url}{EVALUATE_PATH}",
                {
                    "question": question,
                    "answer": str(answer),
                    "expected_keyword": expected_keyword,
                    "expected_policy": expected_policy,
                },
            )
            try:
                evaluation_body = evaluation_response.json()
            except ValueError:
                evaluation_body = {"text": evaluation_response.text}

            status_pass = actual_status == expected_status
            keyword_pass = expected_keyword in str(answer)
            evaluation_pass = evaluation_response.status_code == 200
            result = "PASS" if status_pass and keyword_pass and evaluation_pass else "FAIL"

            results.append({
                "case_id": case["case_id"],
                "category": case["category"],
                "model_type": model_type,
                "question": question,
                "expected_status": expected_status,
                "actual_status": actual_status,
                "expected_keyword": expected_keyword,
                "expected_policy": expected_policy,
                "answer": answer,
                "response_body": response_body,
                "evaluation_status": evaluation_response.status_code,
                "evaluation_body": evaluation_body,
                "status_pass": status_pass,
                "keyword_pass": keyword_pass,
                "evaluation_pass": evaluation_pass,
                "result": result,
            })
    finally:
        if should_close_client:
            http_client.close()
    save_json_report(results, REPORT_DIR / "evaluation_result.json")
    save_csv_report(results, REPORT_DIR / "evaluation_result.csv")
    save_markdown_report(results, REPORT_DIR / "final_quality_report.md")
    return results


if __name__ == "__main__":
    run_quality_pipeline("rule_based")
