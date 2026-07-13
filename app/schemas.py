from typing import Literal, Optional
from pydantic import BaseModel, Field

ModelType = Literal["rule_based", "api_based"]

class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, description="사용자 질문")
    model_type: ModelType = Field("rule_based", description="답변 생성 방식")

class AskResponse(BaseModel):
    question: str
    model_type: ModelType
    answer: str

class EvaluationRequest(BaseModel):
    question: str = Field(..., min_length=1)
    answer: str = Field(..., min_length=1)
    expected_keyword: str = ""
    expected_policy: str = ""

class EvaluationResponse(BaseModel):
    rule_validation: dict
    evaluation: dict

class HealthResponse(BaseModel):
    status: str
    service: str
    version: str

class MetricsResponse(BaseModel):
    total_requests: int
    success_requests: int
    failed_requests: int
    success_rate: float
    avg_latency_ms: float
