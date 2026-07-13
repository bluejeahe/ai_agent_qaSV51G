# AI Agent Quality Monitoring Platform

FastAPI 기반 AI Agent API를 테스트하고, pytest, k6, Prometheus, Grafana, Streamlit으로 품질과 성능을 확인하는 프로젝트입니다.

주 사용자는 AI Agent 운영·QA 담당자입니다. 정상 응답뿐 아니라 유해 요청, 서버 오류, 지연과 timeout을 재현하고 품질·성능 지표를 근거로 배포 여부를 판단할 수 있습니다.

- [평가 기준별 발표 증빙](docs/presentation_evidence.md)
- [테스트 및 배포 판정 기준](docs/test_plan.md)
- [장애 기록과 개선 내용](docs/defect_report.md)

## Project Paths

- `app/main.py`: FastAPI ASGI 엔트리포인트
- `quality/quality_pipeline.py`: 품질 평가 파이프라인
- `quality/test_cases.json`: 평가용 테스트 케이스
- `quality/reports/`: 평가 결과 출력 경로
- `dashboard/streamlit_appv2.py`: Streamlit 대시보드 실행 파일
- `monitoring/prometheus.yml`: Docker Compose용 Prometheus 설정
- `monitoring/grafana/`: Grafana datasource/dashboard provisioning
- `performance/`: k6 성능 테스트와 결과
- `docs/`: 보고서와 프로젝트 문서
- `tests/`: pytest 테스트 코드

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

## Run API

```powershell
uvicorn app.main:app --reload
```

- Swagger UI: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

## Run Quality Checks

API 서버를 먼저 실행한 뒤 별도 터미널에서 실행합니다.

```powershell
python -m quality.quality_pipeline
pytest -q
streamlit run dashboard/streamlit_appv2.py
```

## Run With Docker

Docker Compose는 `.env` 파일을 참조하므로, 최초 1회 `.env.example`을 복사한 뒤 실행합니다.

```powershell
copy .env.example .env
docker compose -p qa -f docker-compose.yml up -d --build
```

- FastAPI: http://127.0.0.1:8000
- Prometheus: http://127.0.0.1:9090
- Grafana: http://127.0.0.1:3000

Grafana에 데이터가 보이지 않으면 Prometheus target 상태를 먼저 확인합니다.

```powershell
curl.exe http://127.0.0.1:9090/api/v1/targets
curl.exe "http://127.0.0.1:9090/api/v1/query?query=ai_agent_requests_total"
```

이 프로젝트의 Prometheus 설정은 FastAPI의 `/prometheus` endpoint를 수집해야 합니다.

Streamlit과 Prometheus는 모두 호스트에 공개된 동일한 FastAPI(`127.0.0.1:8000`)를
기준으로 동작합니다. 다른 주소를 사용할 때는 Streamlit 실행 전에 환경변수를 지정합니다.

```powershell
$env:AI_AGENT_API_URL = "http://127.0.0.1:8000"
$env:PROMETHEUS_URL = "http://127.0.0.1:9090"
$env:GRAFANA_URL = "http://127.0.0.1:3000"
streamlit run dashboard/streamlit_appv2.py
```

모니터링 설정 변경 후에는 Prometheus 컨테이너를 다시 생성합니다.

```powershell
docker compose -p qa -f docker-compose.yml up -d --build --force-recreate prometheus
```
