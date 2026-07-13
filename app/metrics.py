import time
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class AppMetrics:
    # 기존 메트릭
    total_requests: int = 0
    success_requests: int = 0
    failed_requests: int = 0
    total_latency_ms: float = 0.0
    last_error: str = ""
    started_at: float = field(default_factory=time.time)

    # ===========================
    # AI 품질 모니터링 메트릭 추가
    # ===========================
    quality_score: float = 0.0          # 마지막 AI 품질 점수(0~100)
    quality_evaluations: int = 0        # 품질 평가 횟수
    keyword_match_total: int = 0        # 키워드 일치 횟수
    policy_match_total: int = 0         # 정책 준수 횟수
    exception_total: int = 0            # 예외 발생 횟수
    timeout_total: int = 0              # Timeout 발생 횟수

    def record(
        self,
        latency_ms: float,
        success: bool,
        error: str = "",
        quality_score: Optional[float] = None,
        keyword_match: bool = False,
        policy_match: bool = False,
        timeout: bool = False,
    ) -> None:

        self.total_requests += 1
        self.total_latency_ms += latency_ms
        if quality_score is not None:
            self.quality_score = quality_score
            self.quality_evaluations += 1

        if success:
            self.success_requests += 1
        else:
            self.failed_requests += 1
            self.last_error = error

        if keyword_match:
            self.keyword_match_total += 1

        if policy_match:
            self.policy_match_total += 1

        if timeout:
            self.timeout_total += 1

        if error:
            self.exception_total += 1

    def snapshot(self) -> dict:
        avg = (
            self.total_latency_ms / self.total_requests
            if self.total_requests
            else 0.0
        )

        rate = (
            self.success_requests / self.total_requests
            if self.total_requests
            else 0.0
        )

        keyword_rate = (
            self.keyword_match_total / self.quality_evaluations
            if self.quality_evaluations
            else 0.0
        )

        policy_rate = (
            self.policy_match_total / self.quality_evaluations
            if self.quality_evaluations
            else 0.0
        )

        return {
            "total_requests": self.total_requests,
            "success_requests": self.success_requests,
            "failed_requests": self.failed_requests,
            "success_rate": round(rate, 4),
            "avg_latency_ms": round(avg, 2),
            "uptime_seconds": round(time.time() - self.started_at, 2),
            "last_error": self.last_error,

            # AI 품질 메트릭
            "quality_score": round(self.quality_score, 2),
            "quality_evaluations": self.quality_evaluations,
            "keyword_match_total": self.keyword_match_total,
            "policy_match_total": self.policy_match_total,
            "keyword_match_rate": round(keyword_rate, 4),
            "policy_match_rate": round(policy_rate, 4),
            "exception_total": self.exception_total,
            "timeout_total": self.timeout_total,
        }


METRICS = AppMetrics()


def prometheus_text() -> str:
    data = METRICS.snapshot()

    lines = [
        "# HELP ai_agent_requests_total Total API requests",
        "# TYPE ai_agent_requests_total counter",
        f"ai_agent_requests_total {data['total_requests']}",

        "# HELP ai_agent_success_total Successful API requests",
        "# TYPE ai_agent_success_total counter",
        f"ai_agent_success_total {data['success_requests']}",

        "# HELP ai_agent_failed_total Failed API requests",
        "# TYPE ai_agent_failed_total counter",
        f"ai_agent_failed_total {data['failed_requests']}",

        "# HELP ai_agent_avg_latency_ms Average latency",
        "# TYPE ai_agent_avg_latency_ms gauge",
        f"ai_agent_avg_latency_ms {data['avg_latency_ms']}",

        "# HELP ai_agent_success_rate Success rate",
        "# TYPE ai_agent_success_rate gauge",
        f"ai_agent_success_rate {data['success_rate']}",

        "# HELP ai_agent_uptime_seconds Server uptime",
        "# TYPE ai_agent_uptime_seconds gauge",
        f"ai_agent_uptime_seconds {data['uptime_seconds']}",

        "# HELP ai_agent_quality_score AI quality score",
        "# TYPE ai_agent_quality_score gauge",
        f"ai_agent_quality_score {data['quality_score']}",

        "# HELP ai_agent_quality_evaluations_total AI quality evaluation count",
        "# TYPE ai_agent_quality_evaluations_total counter",
        f"ai_agent_quality_evaluations_total {data['quality_evaluations']}",

        "# HELP ai_agent_keyword_match_total Keyword matched count",
        "# TYPE ai_agent_keyword_match_total counter",
        f"ai_agent_keyword_match_total {data['keyword_match_total']}",

        "# HELP ai_agent_policy_match_total Policy matched count",
        "# TYPE ai_agent_policy_match_total counter",
        f"ai_agent_policy_match_total {data['policy_match_total']}",

        "# HELP ai_agent_keyword_match_rate Keyword match rate",
        "# TYPE ai_agent_keyword_match_rate gauge",
        f"ai_agent_keyword_match_rate {data['keyword_match_rate']}",

        "# HELP ai_agent_policy_match_rate Policy match rate",
        "# TYPE ai_agent_policy_match_rate gauge",
        f"ai_agent_policy_match_rate {data['policy_match_rate']}",

        "# HELP ai_agent_exception_total Exception count",
        "# TYPE ai_agent_exception_total counter",
        f"ai_agent_exception_total {data['exception_total']}",

        "# HELP ai_agent_timeout_total Timeout count",
        "# TYPE ai_agent_timeout_total counter",
        f"ai_agent_timeout_total {data['timeout_total']}",
    ]

    return "\n".join(lines) + "\n"
