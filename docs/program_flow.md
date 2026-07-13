# 프로그램 흐름 구조도 및 출력파일 요약분석

## 1. 전체 구조도

```mermaid
flowchart TD
    Client[Client / Test Runner / Dashboard] --> Main[FastAPI app.main]

    Main --> Health[GET /health]
    Main --> Ask[POST /ask]
    Main --> Evaluate[POST /evaluate]
    Main --> Metrics[GET /metrics]
    Main --> Prometheus[GET /prometheus]
    Main --> FaultLab[GET /fault-lab]

    Ask --> AskSchema[AskRequest 검증]
    AskSchema --> ServiceAgent[service_agent.get_answer]
    ServiceAgent --> RuleAgent[Rule-based Agent]
    ServiceAgent --> ApiAgent[OpenAI API Agent]
    RuleAgent --> Knowledge[knowledge_base.APP_KNOWLEDGE / SAFETY_REFUSAL]
    ApiAgent --> OpenAI[OpenAI Responses API]
    ApiAgent --> RuleAgent
    ServiceAgent --> AskResponse[AskResponse 반환]

    Evaluate --> EvalSchema[EvaluationRequest 검증]
    EvalSchema --> QualityPipeline[evaluate_single_answer]
    QualityPipeline --> RuleValidator[quality.rule_validator]
    QualityPipeline --> JudgeAgent[app.judge_agent]
    JudgeAgent --> LocalJudge[Local Judge]
    JudgeAgent --> LLMJudge[OpenAI Judge]
    QualityPipeline --> EvaluationResponse[EvaluationResponse 반환]

    Metrics --> Snapshot[metrics.METRICS.snapshot]
    Prometheus --> PromText[metrics.prometheus_text]
    FaultLab --> FaultScenario[fault_lab.run_fault_scenario]

    AskResponse --> RecordMetrics[METRICS.record]
    EvaluationResponse --> RecordMetrics
    FaultScenario --> RecordMetrics
    RecordMetrics --> Logs[logs/ai_agent_quality_YYYY-MM-DD.log]
```

## 2. 품질평가 배치 흐름

```mermaid
flowchart TD
    Start[python -m quality.quality_pipeline] --> LoadCases[quality/test_cases.json 로드]
    LoadCases --> CallAsk[POST /ask 호출]
    CallAsk --> GetAnswer[답변 또는 오류 상세 추출]
    GetAnswer --> CallEvaluate[POST /evaluate 호출]
    CallEvaluate --> RuleCheck[상태 코드 / 키워드 / 평가 API 성공 여부 확인]
    RuleCheck --> Result[PASS 또는 FAIL 산정]
    Result --> Json[quality/reports/evaluation_result.json]
    Result --> Csv[quality/reports/evaluation_result.csv]
    Result --> Md[quality/reports/final_quality_report.md]
```

## 3. 주요 입력

| 입력 위치 | 입력 데이터 | 사용 목적 |
|---|---|---|
| `POST /ask` | `question`, `model_type` | 사용자 질문에 대한 Agent 답변 생성 |
| `POST /evaluate` | `question`, `answer`, `expected_keyword`, `expected_policy` | 생성 답변의 규칙 기반 검증 및 Judge 평가 |
| `GET /fault-lab` | `scenario`, `delay_seconds` | 정상, 지연, 500 오류, 타임아웃 상황 실습 |
| `quality/test_cases.json` | 테스트 케이스 목록 | 품질평가 자동 실행의 기준 데이터 |
| `.env` | `USE_OPENAI`, `OPENAI_API_KEY`, `OPENAI_MODEL`, `APP_VERSION` | API 기반 Agent/Judge 사용 여부 및 앱 설정 |

## 4. 주요 처리

| 처리 모듈 | 역할 |
|---|---|
| `app/main.py` | FastAPI 엔드포인트 정의, 요청 처리, 메트릭 기록, 예외 응답 처리 |
| `app/service_agent.py` | 규칙 기반 또는 API 기반 답변 생성 |
| `app/knowledge_base.py` | 테스트 질문에 대한 고정 답변과 안전 거절 문구 관리 |
| `quality/rule_validator.py` | 기대 키워드, 안전성, API 오류 문구를 규칙으로 검증 |
| `app/judge_agent.py` | 로컬 Judge 또는 OpenAI Judge로 품질 점수 산정 |
| `app/metrics.py` | 요청 수, 성공률, 지연시간, 품질 점수, 예외/타임아웃 지표 집계 |
| `quality/report_generator.py` | JSON, CSV, Markdown 평가 결과 파일 생성 |

## 5. 주요 출력

| 출력 | 경로 또는 API | 내용 |
|---|---|---|
| API 답변 | `POST /ask` | 질문, 모델 타입, Agent 답변 |
| 품질평가 응답 | `POST /evaluate` | 규칙 검증 결과와 Judge 평가 결과 |
| 운영 지표 JSON | `GET /metrics` | 요청 수, 성공률, 평균 지연시간, 품질 지표 |
| Prometheus 지표 | `GET /prometheus` | Prometheus가 수집 가능한 text format 메트릭 |
| 장애 실습 응답 | `GET /fault-lab` | 정상/지연/오류/타임아웃 시나리오 결과 |
| 실행 로그 | `logs/ai_agent_quality_YYYY-MM-DD.log` | 요청 성공/실패, 지연시간, 오류 상세 |
| 상세 평가 결과 | `quality/reports/evaluation_result.json` | 케이스별 API 응답, 평가 응답, PASS/FAIL 증적 |
| 표 형식 평가 결과 | `quality/reports/evaluation_result.csv` | 케이스별 핵심 컬럼 중심의 분석용 표 |
| 최종 품질 보고서 | `quality/reports/final_quality_report.md` | 총 테스트 수, PASS 수, PASS 비율, 케이스별 결과 요약 |

## 6. 출력파일 요약분석

### `quality/reports/final_quality_report.md`

- 현재 총 4개 테스트 케이스가 실행되었고 4개 모두 PASS입니다.
- PASS 비율은 100.0%입니다.
- 검증 범위는 정상 기능 2건, 오류 처리 1건, 성능 테스트 1건입니다.
- 제출용 또는 리뷰용으로 가장 읽기 쉬운 요약 산출물입니다.

### `quality/reports/evaluation_result.csv`

- `case_id`, `category`, `model_type`, `question`, `expected_status`, `actual_status`, `expected_keyword`, `answer`, `status_pass`, `keyword_pass`, `result`를 담습니다.
- Excel, pandas, Streamlit, Grafana 보조 데이터처럼 표 기반 분석에 적합합니다.
- 현재 모든 케이스에서 기대 상태 코드와 실제 상태 코드가 일치하고, 기대 키워드도 답변에 포함되어 있습니다.

### `quality/reports/evaluation_result.json`

- 가장 상세한 증적 파일입니다.
- 각 테스트 케이스마다 원본 응답(`response_body`), 평가 API 응답(`evaluation_body`), 상태 검증, 키워드 검증, 최종 결과를 모두 보관합니다.
- 실패 원인을 추적하거나 자동화 파이프라인에서 후속 처리를 할 때 가장 유용합니다.

## 7. 현재 결과 해석

현재 산출물 기준으로는 핵심 품질 게이트가 정상 동작합니다. 수도 질문과 인사 질문은 기대 키워드를 포함해 정상 응답했고, 오류 발생 요청은 의도한 500 상태와 오류 메시지로 처리되었습니다. 지연 응답 케이스도 200 상태와 지연 관련 문구를 반환해 성능 테스트 시나리오가 정상적으로 검증되었습니다.

다만 현재 테스트 케이스는 4개로 작고, `expected_policy`가 비어 있어 정책 기반 평가는 제한적입니다. 안전성, 금칙어, 긴 입력, 빈 입력, API 기반 모델 장애, 타임아웃 같은 부정 케이스를 추가하면 운영 품질 판단력이 더 좋아집니다.
