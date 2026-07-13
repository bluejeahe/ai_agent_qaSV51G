# 실행 및 발표 명령 요약

## 1. 설치와 실행

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
docker compose -p qa -f docker-compose.yml up -d --build
```

| 서비스 | 주소 |
|---|---|
| FastAPI 안내 | http://127.0.0.1:8000/ |
| Swagger API 문서 | http://127.0.0.1:8000/docs |
| Prometheus | http://127.0.0.1:9090 |
| Grafana | http://127.0.0.1:3000 |
| Streamlit 운영 대시보드 | http://127.0.0.1:8503 |

## 2. 평가 근거 생성

```powershell
# 기능·오류·지표 회귀 테스트
.\.venv\Scripts\python.exe -m pytest -q

# 실제 API 기반 품질 평가 결과(JSON/CSV/Markdown)
python -m quality

# 실제 부하 테스트와 성능 판정 보고서
k6 run --summary-export performance/k6_summary.json performance/k6_test.js
python performance/generate_k6_report.py

# 통합 운영 화면
.\.venv\Scripts\streamlit.exe run dashboard\streamlit_appv2.py --server.port 8503
```

## 3. 오류 상황 재현

```powershell
curl.exe "http://127.0.0.1:8000/fault-lab?scenario=normal"
curl.exe "http://127.0.0.1:8000/fault-lab?scenario=delay&delay_seconds=1"
curl.exe "http://127.0.0.1:8000/fault-lab?scenario=error500"
curl.exe "http://127.0.0.1:8000/fault-lab?scenario=timeout&delay_seconds=1"
curl.exe "http://127.0.0.1:8000/prometheus"
```

500 재현 후 `ai_agent_exception_total`, 504 재현 후 `ai_agent_timeout_total` 증가를 확인한다. 로그는 `logs/ai_agent_quality_YYYY-MM-DD.log`에 기록된다.

## 4. 배포 판단

- pytest 전체 PASS
- 품질 테스트 케이스 전체 PASS
- k6 요청 수 1건 이상, P95 1,000ms 미만, 오류율 5% 미만
- Prometheus target UP 및 Grafana 핵심 패널 조회 가능
- 하나라도 FAIL 또는 NOT RUN이면 배포 보류

상세 근거는 `docs/presentation_evidence.md`, `docs/test_plan.md`, `docs/defect_report.md`를 확인한다.
