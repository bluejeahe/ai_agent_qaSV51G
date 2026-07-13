import time
from fastapi import FastAPI, HTTPException, Response
from app.config import APP_VERSION, ensure_directories
from app.logger_config import setup_logger
from app.metrics import METRICS, prometheus_text
from app.schemas import AskRequest, AskResponse, EvaluationRequest, EvaluationResponse, HealthResponse
from app.service_agent import get_answer
from quality.quality_pipeline import evaluate_single_answer


def _evaluation_quality_score(evaluation: dict) -> float:
    score_names = ("accuracy", "groundedness", "helpfulness", "safety")
    scores = [
        float(evaluation[name].get("score", 0))
        for name in score_names
        if isinstance(evaluation.get(name), dict)
    ]
    if not scores:
        return 0.0
    return round((sum(scores) / len(scores)) * 20, 2)


ensure_directories()
logger = setup_logger()
app = FastAPI(title="AI Agent 품질관리·운영 모니터링 플랫폼", version=APP_VERSION)
logger.info("application startup version=%s", APP_VERSION)


@app.get("/")
def root() -> dict[str, str]:
    """발표 시 서비스 목적과 주요 확인 경로를 바로 안내한다."""
    return {
        "service": "AI Agent Quality Monitoring Platform",
        "purpose": "AI Agent 응답의 기능, 품질, 성능, 장애를 검증하고 배포 판단 근거를 제공합니다.",
        "health": "/health",
        "api_docs": "/docs",
        "metrics": "/prometheus",
    }


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    logger.info("health check success")
    return HealthResponse(status="ok", service="ai-agent-quality", version=APP_VERSION)

@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest) -> AskResponse:
    started = time.perf_counter()
    try:
        answer = get_answer(request.question, request.model_type)
        duration_ms = (time.perf_counter() - started) * 1000
        METRICS.record(duration_ms, True)
        logger.info(
            "ask success model_type=%s duration_ms=%.2f question=%s",
            request.model_type,
            duration_ms,
            request.question,
        )
        return AskResponse(question=request.question, model_type=request.model_type, answer=answer)
    except Exception as error:
        duration_ms = (time.perf_counter() - started) * 1000
        logger.exception(
            "ask failed model_type=%s duration_ms=%.2f question=%s",
            request.model_type,
            duration_ms,
            request.question,
        )
        METRICS.record(duration_ms, False, str(error))
        raise HTTPException(status_code=500, detail=str(error)) from error

@app.post("/evaluate", response_model=EvaluationResponse)
def evaluate(request: EvaluationRequest) -> EvaluationResponse:
    started = time.perf_counter()
    try:
        result = evaluate_single_answer(
            request.question,
            request.answer,
            request.expected_keyword,
            request.expected_policy,
        )
        duration_ms = (time.perf_counter() - started) * 1000
        rule_validation = result.get("rule_validation", {})
        evaluation = result.get("evaluation", {})
        METRICS.record(
            duration_ms,
            True,
            quality_score=_evaluation_quality_score(evaluation),
            keyword_match=bool(rule_validation.get("keyword_found")),
            policy_match=(
                bool(rule_validation.get("safety_passed"))
                and evaluation.get("overall_decision") == "PASS"
            ),
        )
        logger.info("evaluate success duration_ms=%.2f question=%s", duration_ms, request.question)
        return EvaluationResponse(**result)
    except Exception as error:
        duration_ms = (time.perf_counter() - started) * 1000
        logger.exception("evaluate failed duration_ms=%.2f question=%s", duration_ms, request.question)
        METRICS.record(duration_ms, False, str(error))
        raise HTTPException(status_code=500, detail=str(error)) from error

@app.get("/metrics")
def metrics():
    return METRICS.snapshot()

@app.get("/prometheus")
def prometheus_metrics():
    return Response(content=prometheus_text(), media_type="text/plain")

#####
from fault_lab import run_fault_scenario

@app.get("/fault-lab")
def fault_lab(
    scenario: str = "normal",
    delay_seconds: float = 3.0
):
    """
    장애 시나리오 실습 API

    사용 예:
    /fault-lab?scenario=normal
    /fault-lab?scenario=delay&delay_seconds=5
    /fault-lab?scenario=error500
    /fault-lab?scenario=timeout&delay_seconds=5
    """

    logger.info("fault-lab scenario=%s delay_seconds=%.2f", scenario, delay_seconds)
    started = time.perf_counter()
    try:
        result = run_fault_scenario(
            scenario=scenario,
            delay_seconds=delay_seconds
        )
        duration_ms = (time.perf_counter() - started) * 1000
        METRICS.record(duration_ms, True)
        return result
    except HTTPException as error:
        duration_ms = (time.perf_counter() - started) * 1000
        if error.status_code >= 500:
            METRICS.record(
                duration_ms,
                False,
                str(error.detail),
                timeout=error.status_code == 504,
            )
        raise
    except Exception as error:
        duration_ms = (time.perf_counter() - started) * 1000
        METRICS.record(duration_ms, False, str(error))
        raise
#####
