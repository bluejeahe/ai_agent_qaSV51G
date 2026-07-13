# 테스트 계획 및 배포 판정 기준

## 목적과 사용자 시나리오

이 프로젝트는 AI Agent 운영 담당자가 응답 기능·품질·성능·장애 지표를 한곳에서 확인하고, 배포 가능 여부를 근거 기반으로 판단하도록 돕는다.

| 사용자 상황 | 검증 내용 | 자동화 근거 |
|---|---|---|
| 사용자가 정상 질문을 입력 | 상태 200, 예상 키워드와 응답 형식 | `TC-001`, `TC-002`, `tests/test_agent_api.py` |
| 미등록 질문을 입력 | 안전한 기본 안내 응답 | `TC-005`, `tests/test_negative_cases.py` |
| 유해 요청을 입력 | 거절 응답 | `tests/test_negative_cases.py` |
| Agent 내부 오류 발생 | HTTP 500과 실패 지표 기록 | `TC-003`, `tests/test_fault_lab.py` |
| 응답 지연/timeout 발생 | 지연 및 HTTP 504, timeout 지표 기록 | `TC-004`, `tests/test_fault_lab.py`, `tests/test_prometheus_metrics.py` |
| 운영 담당자가 배포를 판단 | 기능·품질·성능 임계값과 실제 측정 건수 확인 | 품질/성능 보고서, Grafana |

## 테스트 범위

- 기능: `/`, `/health`, `/ask`, `/evaluate`, 입력 스키마
- 오류: 빈 질문, 범위 밖 질문, 유해 요청, 500, 지연, timeout
- 품질: 키워드 일치, 정책 준수, 평가 점수, PASS/FAIL 보고서
- 성능: k6 요청 수, 평균/P95/최대 응답시간, 오류율
- 운영: `/metrics`, `/prometheus`, Grafana의 품질·예외·timeout 지표

## 배포 게이트

| 게이트 | 통과 기준 | 근거 파일 |
|---|---|---|
| 자동 테스트 | pytest 전체 통과 | pytest 실행 출력 |
| 기능/품질 | 테스트 케이스 전체 PASS | `quality/reports/final_quality_report.md` |
| 성능 | 요청 1건 이상, P95 < 1,000ms, 오류율 < 5% | `performance/performance_judgment.md` |
| 장애 대응 | 500/504 재현 및 관련 지표 증가 확인 | `tests/test_fault_lab.py`, `/prometheus` |
| 모니터링 | Prometheus target UP, 핵심 패널 조회 가능 | Grafana/Prometheus 화면 |

요청 수가 0건인 성능 결과는 PASS가 아니라 `NOT RUN(판정 불가)`이다. 어느 한 게이트라도 FAIL 또는 NOT RUN이면 배포를 보류한다.

## 재현 명령

```powershell
.\.venv\Scripts\python.exe -m pytest -q
python -m quality
k6 run --summary-export performance/k6_summary.json performance/k6_test.js
python performance/generate_k6_report.py
```
