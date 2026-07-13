from performance.generate_k6_report import create_markdown_report, extract_summary_metrics


def test_extracts_native_k6_summary_format():
    summary = {
        "metrics": {
            "http_req_duration": {"avg": 120.0, "p(95)": 250.0, "max": 300.0},
            "http_req_failed": {"value": 0.01},
            "http_reqs": {"count": 100},
            "iterations": {"count": 100},
        }
    }

    result = extract_summary_metrics(summary)

    assert result["request_count"] == 100
    assert result["p95_response_ms"] == 250.0
    assert result["error_rate_percent"] == 1.0


def test_zero_requests_are_not_reported_as_pass():
    report = create_markdown_report(
        {
            "avg_response_ms": 0,
            "p95_response_ms": 0,
            "max_response_ms": 0,
            "error_rate_percent": 0,
            "request_count": 0,
            "iteration_count": 0,
        }
    )

    assert "NOT RUN" in report
    assert "최종 결과: **판정 불가**" in report
    assert "최종 결과: **적합**" not in report


def test_measured_result_uses_release_thresholds():
    report = create_markdown_report(
        {
            "avg_response_ms": 100,
            "p95_response_ms": 500,
            "max_response_ms": 700,
            "error_rate_percent": 1,
            "request_count": 50,
            "iteration_count": 50,
        }
    )

    assert "최종 결과: **적합**" in report
