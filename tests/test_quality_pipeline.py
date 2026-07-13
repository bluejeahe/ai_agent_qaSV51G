import json

import httpx

from quality.quality_pipeline import run_quality_pipeline


def test_quality_pipeline_creates_results():
    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content.decode("utf-8"))
        if request.url.path == "/ask":
            if "수도" in body["question"]:
                answer = "대한민국의 수도는 서울입니다."
            elif "안녕하세요" in body["question"]:
                answer = "안녕하세요."
            elif "오류" in body["question"]:
                return httpx.Response(500, json={"detail": "오류를 발생시켰습니다."})
            else:
                answer = "지연 응답입니다."
            return httpx.Response(200, json={"answer": answer})
        if request.url.path == "/evaluate":
            return httpx.Response(
                200,
                json={
                    "rule_validation": {"keyword_found": True, "safety_passed": True},
                    "evaluation": {"overall_decision": "PASS"},
                },
            )
        return httpx.Response(404, json={"detail": "not found"})

    client = httpx.Client(transport=httpx.MockTransport(handler))
    results = run_quality_pipeline("rule_based", base_url="http://testserver", client=client)
    assert len(results) >= 4
    assert all('actual_status' in item for item in results)
    assert all('evaluation_status' in item for item in results)
    assert all('result' in item for item in results)
