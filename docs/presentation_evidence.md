# 발표 평가 기준별 증빙 가이드

| 평가 기준 | 보여줄 내용 | 증빙 위치 |
|---|---|---|
| 목적/문제 | 운영 담당자가 품질과 배포 여부를 판단 | `README.md`, `GET /` |
| 핵심 기능 | 질문→응답→평가→지표→대시보드 흐름 | `docs/program_flow.md`, Swagger |
| 오류 테스트 | 빈 입력·유해 요청·500·지연·504 | `tests/test_negative_cases.py`, `tests/test_fault_lab.py` |
| 테스트 근거 | 케이스별 실제/예상값과 PASS/FAIL | `quality/reports/`, pytest 출력 |
| 성능/안전성 | P95·오류율·정책 준수·예외·timeout | 성능 보고서, Grafana |
| 운영 모니터링 | 요청/성공률/지연/품질/예외/timeout | `/prometheus`, Grafana |
| 장애 개선 | 증상→원인→조치→회귀 테스트 | `docs/defect_report.md` |
| 배포 판단 | 모든 배포 게이트 통과 여부 | `docs/test_plan.md` |
| 실제 사용자 | 정상·미등록·유해·오류·지연 시나리오 | `quality/test_cases.json`, pytest |
| 개선 방향 | CI 게이트, 알림, MTTR, 외부 API 복원력 | `docs/defect_report.md` |

발표에서는 대시보드 화면만 보여주지 말고, 아래 순서로 하나의 판정 근거를 연결한다.

1. pytest 전체 통과 결과
2. 품질 보고서의 케이스별 예상값/실제값
3. k6의 실제 요청 수와 P95·오류율
4. Grafana의 품질·예외·timeout 패널
5. 장애 보고서의 조치와 재발 방지 테스트

실행하지 않은 결과, 요청 수 0건, 오래된 캡처는 배포 근거로 사용하지 않는다.
