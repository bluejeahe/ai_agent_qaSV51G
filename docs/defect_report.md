# 장애 기록 및 개선 보고서

## 장애 이력

| ID | 증상/영향 | 재현 | 관측 근거 | 원인 | 개선 | 재발 방지 |
|---|---|---|---|---|---|---|
| DEF-001 | 내부 오류 시 요청 실패(500) | `/fault-lab?scenario=error500` | error 로그, `ai_agent_exception_total` 증가 | 의도적으로 발생시킨 서버 예외 | HTTP 상태와 오류 로그를 일관되게 반환·기록 | `test_error500_response`, Prometheus 회귀 테스트 |
| DEF-002 | timeout 시 응답 불가(504) | `/fault-lab?scenario=timeout&delay_seconds=1` | `ai_agent_timeout_total` 증가 | 처리시간이 허용시간을 초과한 상황 모사 | timeout을 일반 실패와 분리 집계 | `test_timeout_response`, timeout 지표 검증 |
| DEF-003 | 요청 0건 성능 결과가 적합으로 표시됨 | 빈 k6 summary로 보고서 생성 | 요청 0건, P95 0ms인데 PASS | 누락 메트릭 기본값 0을 실제 측정값으로 오인 | 0건은 NOT RUN 처리, k6 JSON 두 형식 지원 | `tests/test_performance_report.py` |

## 장애 대응 절차

1. Grafana에서 예외·timeout 증가 시각과 요청 성공률을 확인한다.
2. 같은 시각의 `logs/ai_agent_quality_YYYY-MM-DD.log`에서 요청과 stack trace를 찾는다.
3. `/fault-lab` 또는 해당 테스트 케이스로 장애를 재현한다.
4. 원인을 수정하고 pytest·품질 파이프라인·k6를 다시 실행한다.
5. 배포 게이트를 모두 통과한 결과 파일과 대시보드 화면을 증적으로 남긴다.

## 후속 개선 방향

- timeout 임계값과 알림 규칙을 실제 서비스 SLO에 맞춰 설정한다.
- CI에서 pytest와 성능 보고서의 NOT RUN/FAIL을 배포 차단 조건으로 연결한다.
- 장애별 담당자, 탐지 시각, 복구 시각(MTTR)을 구조화해 기록한다.
- 외부 모델 API를 사용할 때 재시도 횟수와 circuit breaker 지표를 추가한다.
