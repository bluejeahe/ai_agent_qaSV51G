from __future__ import annotations

import json
import os
from pathlib import Path

import httpx
import pandas as pd
import streamlit as st


BASE_DIR = Path(__file__).resolve().parents[1]
QUALITY_REPORT_DIR = BASE_DIR / "quality" / "reports"
PERFORMANCE_DIR = BASE_DIR / "performance"

API_BASE_URL = os.getenv("AI_AGENT_API_URL", "http://127.0.0.1:8000").rstrip("/")
PROMETHEUS_URL = os.getenv("PROMETHEUS_URL", "http://127.0.0.1:9090").rstrip("/")
GRAFANA_URL = os.getenv("GRAFANA_URL", "http://127.0.0.1:3000").rstrip("/")

EVALUATION_CSV = QUALITY_REPORT_DIR / "evaluation_result.csv"
QUALITY_REPORT_MD = QUALITY_REPORT_DIR / "final_quality_report.md"
K6_SUMMARY_JSON = PERFORMANCE_DIR / "k6_summary.json"
K6_REPORT_MD = PERFORMANCE_DIR / "performance_judgment.md"
LOG_CANDIDATES = [
    BASE_DIR / "logs" / "app.log",
    BASE_DIR / "app.log",
    BASE_DIR / "quality" / "app.log",
]


st.set_page_config(
    page_title="AI Agent 운영·모니터링 대시보드",
    page_icon=":bar_chart:",
    layout="wide",
)


def inject_style() -> None:
    st.markdown(
        """
        <style>
        .block-container {
            max-width: 1180px;
            padding-top: 5rem;
            padding-bottom: 4rem;
        }
        [data-testid="stSidebar"] {
            background: #f3f6fa;
        }
        [data-testid="stSidebar"] .block-container {
            padding-top: 5.5rem;
        }
        .service-box {
            background: #ffffff;
            border-radius: 8px;
            padding: 1rem 1.2rem;
            font-family: Consolas, "Courier New", monospace;
            color: #111827;
        }
        .ok-box {
            background: #e8f8ee;
            color: #139447;
            border-radius: 7px;
            padding: 1rem 1.2rem;
            margin: 0.5rem 0 1rem;
            font-weight: 600;
        }
        .error-box {
            background: #ffe8e8;
            color: #cc2f2f;
            border-radius: 7px;
            padding: 1rem 1.2rem;
            margin: 0.5rem 0 1rem;
            font-weight: 600;
        }
        .info-box {
            background: #eaf4ff;
            color: #005fab;
            border-radius: 7px;
            padding: 1rem 1.2rem;
            margin: 0.75rem 0 1rem;
        }
        div[data-testid="stMetricValue"] {
            font-size: 2.4rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def safe_get_json(url: str, timeout: float = 2.0) -> tuple[bool, dict]:
    try:
        response = httpx.get(url, timeout=timeout)
        try:
            body = response.json()
        except ValueError:
            body = {"text": response.text}
        return response.is_success, body
    except Exception as exc:
        return False, {"error": str(exc)}


def safe_get_text(url: str, timeout: float = 2.0) -> tuple[bool, str]:
    try:
        response = httpx.get(url, timeout=timeout)
        return response.is_success, response.text
    except Exception as exc:
        return False, str(exc)


def safe_post_json(url: str, payload: dict, timeout: float = 15.0) -> tuple[int | None, dict]:
    try:
        response = httpx.post(url, json=payload, timeout=timeout)
        try:
            body = response.json()
        except ValueError:
            body = {"text": response.text}
        return response.status_code, body
    except Exception as exc:
        return None, {"error": str(exc)}


def load_metrics() -> dict[str, float]:
    ok, metrics = safe_get_json(f"{API_BASE_URL}/metrics")
    if not ok:
        return {
            "total_requests": 0,
            "success_count": 0,
            "error_count": 0,
            "error_rate": 0.0,
        }
    total = int(metrics.get("total_requests", 0))
    success = int(metrics.get("success_count", metrics.get("success_requests", metrics.get("normal_response_count", 0))))
    errors = int(metrics.get("error_count", metrics.get("failed_requests", max(total - success, 0))))
    error_rate = float(metrics.get("error_rate", (errors / total * 100) if total else 0.0))
    return {
        "total_requests": total,
        "success_count": success,
        "error_count": errors,
        "error_rate": error_rate,
    }


def render_sidebar() -> None:
    with st.sidebar:
        st.header("운영 메뉴")
        if st.button("전체 화면 새로고침", use_container_width=True):
            st.rerun()

        st.divider()
        st.subheader("서비스 주소")
        st.markdown(f"<div class='service-box'>{API_BASE_URL}</div>", unsafe_allow_html=True)

        st.subheader("빠른 접속")
        st.link_button("FastAPI API 문서 열기", f"{API_BASE_URL}/docs")
        st.link_button("Prometheus 열기", PROMETHEUS_URL)
        st.link_button("Grafana 대시보드 열기", GRAFANA_URL)


def render_header() -> dict[str, float]:
    st.title("AI Agent 운영·모니터링 대시보드")
    st.caption("FastAPI · Prometheus · Grafana · 로그 · 기능 테스트 · k6 성능 테스트 통합 화면")

    health_ok, health_body = safe_get_json(f"{API_BASE_URL}/health")
    metrics = load_metrics()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("서비스 상태", "정상" if health_ok else "중단")
    col2.metric("전체 요청 수", f"{metrics['total_requests']:.0f}")
    col3.metric("정상 응답 수", f"{metrics['success_count']:.0f}")
    col4.metric("오류율", f"{metrics['error_rate']:.2f}%")

    st.session_state["health_body"] = health_body
    return metrics


def render_service_tab(metrics: dict[str, float]) -> None:
    st.header("서비스 상태 확인")
    health_ok, health_body = safe_get_json(f"{API_BASE_URL}/health")
    if health_ok:
        st.markdown("<div class='ok-box'>AI Agent API가 정상적으로 응답하고 있습니다.</div>", unsafe_allow_html=True)
    else:
        st.markdown("<div class='error-box'>AI Agent API 응답을 확인하지 못했습니다.</div>", unsafe_allow_html=True)
    st.json(health_body)

    st.subheader("Prometheus 메트릭 상태")
    prometheus_ok, prometheus_body = safe_get_text(f"{API_BASE_URL}/prometheus")
    if prometheus_ok:
        st.markdown("<div class='ok-box'>Prometheus 수집용 메트릭이 정상적으로 제공되고 있습니다.</div>", unsafe_allow_html=True)
        with st.expander("Prometheus 원문 보기"):
            st.code(prometheus_body, language="text")
    else:
        st.markdown("<div class='error-box'>Prometheus 수집용 메트릭을 확인하지 못했습니다.</div>", unsafe_allow_html=True)
        st.code(prometheus_body, language="text")

    metric_rows = pd.DataFrame(
        [
            {"지표명": "전체 요청 수", "값": f"{metrics['total_requests']:.0f}"},
            {"지표명": "정상 응답 수", "값": f"{metrics['success_count']:.0f}"},
            {"지표명": "오류 발생 수", "값": f"{metrics['error_count']:.0f}"},
            {"지표명": "오류율", "값": f"{metrics['error_rate']:.2f}%"},
        ]
    )
    st.dataframe(metric_rows, hide_index=True, use_container_width=True)


def render_question_tab() -> None:
    st.header("AI Agent 직접 질문 테스트")
    question = st.text_input("질문 입력", value="안녕하세요")
    model_type = st.selectbox("모델 타입", ["rule_based", "api_based"], index=0)

    if st.button("AI Agent에게 질문하기"):
        status_code, body = safe_post_json(
            f"{API_BASE_URL}/ask",
            {"question": question, "model_type": model_type},
        )
        if status_code == 200:
            st.markdown("<div class='ok-box'>정상 응답을 받았습니다.</div>", unsafe_allow_html=True)
        elif status_code is None:
            st.markdown("<div class='error-box'>API 호출에 실패했습니다.</div>", unsafe_allow_html=True)
        else:
            st.markdown(f"<div class='error-box'>오류 발생: HTTP {status_code}</div>", unsafe_allow_html=True)
        st.json(body)

    st.markdown(
        "<div class='info-box'>오류 확인용 문장: 오류를 발생시켜 주세요. 느린 응답 확인용 문장: 응답을 느리게 만들어 주세요.</div>",
        unsafe_allow_html=True,
    )


def find_log_file() -> Path | None:
    ai_agent_logs = sorted(
        (BASE_DIR / "logs").glob("ai_agent_quality_*.log"),
        key=lambda item: item.stat().st_mtime,
        reverse=True,
    )
    if ai_agent_logs:
        return ai_agent_logs[0]

    for path in LOG_CANDIDATES:
        if path.exists():
            return path
    logs = sorted(BASE_DIR.rglob("*.log"), key=lambda item: item.stat().st_mtime, reverse=True)
    return logs[0] if logs else None


def render_log_tab() -> None:
    log_file = find_log_file()
    if not log_file:
        st.warning("표시할 로그 파일이 없습니다.")
        return

    lines = log_file.read_text(encoding="utf-8", errors="replace").splitlines()
    info_count = sum("INFO" in line for line in lines)
    error_count = sum("ERROR" in line for line in lines)

    col1, col2 = st.columns(2)
    col1.metric("INFO 로그 수", info_count)
    col2.metric("ERROR 로그 수", error_count)

    filter_choice = st.selectbox("로그 수준 선택", ["전체", "INFO", "ERROR"])
    filtered = lines
    if filter_choice != "전체":
        filtered = [line for line in lines if filter_choice in line]

    st.code("\n".join(filtered[-250:]) or "표시할 로그가 없습니다.", language="text")


def render_function_test_tab() -> None:
    st.header("자동 기능 테스트 결과")
    if not EVALUATION_CSV.exists():
        st.warning("기능 테스트 결과 CSV가 없습니다. 먼저 품질 테스트 파이프라인을 실행하세요.")
        return

    df = pd.read_csv(EVALUATION_CSV)
    result_column = "result" if "result" in df.columns else "final_result" if "final_result" in df.columns else "overall_decision"
    pass_count = int(df[result_column].eq("PASS").sum()) if result_column in df.columns else 0
    fail_count = int(len(df) - pass_count)

    col1, col2, col3 = st.columns(3)
    col1.metric("전체 테스트", len(df))
    col2.metric("PASS", pass_count)
    col3.metric("FAIL", fail_count)

    st.dataframe(df, hide_index=True, use_container_width=True)

    if QUALITY_REPORT_MD.exists():
        st.subheader("품질 판정 보고서")
        st.markdown(QUALITY_REPORT_MD.read_text(encoding="utf-8"))


def extract_k6_metrics() -> dict[str, float]:
    if not K6_SUMMARY_JSON.exists():
        return {}
    summary = json.loads(K6_SUMMARY_JSON.read_text(encoding="utf-8"))
    metrics = summary.get("metrics", {})

    def value(metric_name: str, value_name: str) -> float:
        metric = metrics.get(metric_name, {})
        values = metric.get("values")
        if isinstance(values, dict):
            return float(values.get(value_name, 0.0))
        return float(metric.get(value_name, metric.get("value", 0.0)))

    return {
        "avg_response_ms": value("http_req_duration", "avg"),
        "p95_response_ms": value("http_req_duration", "p(95)"),
        "error_rate_percent": value("http_req_failed", "rate") * 100,
    }


def render_performance_tab() -> None:
    st.header("k6 성능 테스트 결과")
    metrics = extract_k6_metrics()

    if metrics:
        col1, col2, col3 = st.columns(3)
        col1.metric("평균 응답시간", f"{metrics['avg_response_ms']:.2f} ms")
        col2.metric("P95 응답시간", f"{metrics['p95_response_ms']:.2f} ms")
        col3.metric("오류율", f"{metrics['error_rate_percent']:.2f}%")
    else:
        st.warning("k6 요약 결과가 없습니다. `performance/k6_summary.json` 생성 후 다시 확인하세요.")

    st.subheader("성능 테스트 판정 보고서")
    if K6_REPORT_MD.exists():
        st.markdown(K6_REPORT_MD.read_text(encoding="utf-8"))
    else:
        st.info("성능 테스트 판정 보고서가 없습니다. `python performance/generate_k6_report.py`를 실행하세요.")


def main() -> None:
    inject_style()
    render_sidebar()
    metrics = render_header()

    tabs = st.tabs(["서비스 상태", "AI Agent 질문", "로그 분석", "기능 테스트", "성능 테스트"])
    with tabs[0]:
        render_service_tab(metrics)
    with tabs[1]:
        render_question_tab()
    with tabs[2]:
        render_log_tab()
    with tabs[3]:
        render_function_test_tab()
    with tabs[4]:
        render_performance_tab()


if __name__ == "__main__":
    main()
