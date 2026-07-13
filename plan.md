# 프로젝트 폴더 정리 기준

## 1. 애플리케이션 코드

- `app/`: FastAPI 서비스 코드
  - `main.py`: API 엔트리포인트
  - `service_agent.py`: Agent 응답 생성 로직
  - `knowledge_base.py`: 룰 기반 응답 데이터
  - `judge_agent.py`: 품질 평가 Judge 로직
  - `metrics.py`: 운영 지표 수집
  - `schemas.py`: 요청/응답 스키마
  - `config.py`: 환경 변수와 공통 경로 설정

## 2. 품질 평가

- `quality/`: 품질 평가 파이프라인
  - `quality_pipeline.py`: 테스트 케이스 실행 및 평가 결과 생성
  - `rule_validator.py`: 키워드/안전성/오류 룰 검증
  - `report_generator.py`: JSON, CSV, Markdown 리포트 생성
  - `test_cases.json`: 평가 테스트 케이스
  - `reports/`: 평가 결과 저장 위치

## 3. 대시보드와 모니터링

- `dashboard/`: Streamlit 대시보드
  - `streamlit_appv2.py`: Streamlit 실행 파일
  - `streamlit_app.py`: 이전 기본 대시보드
  - `streamlit_logs.py`: 로그 확인용 대시보드
- `monitoring/`: Docker 기반 Prometheus/Grafana 설정
  - `prometheus.yml`: Prometheus scrape 설정
  - `grafana/`: Grafana datasource, dashboard provisioning
- `prometheus/`: 로컬 Prometheus 설정 보관용

## 4. 성능 테스트

- `performance/`: k6 성능 테스트와 결과
  - `k6_test.js`: k6 테스트 스크립트
  - `generate_k6_report.py`: k6 결과 리포트 생성
  - `k6_summary.json`: k6 실행 결과
  - `performance_judgment.md`: 성능 판단 문서

## 5. 문서와 테스트

- `docs/`: 결과 보고서와 프로젝트 문서
- `tests/`: pytest 테스트 코드
- `README.md`: 실행 방법과 주요 경로 안내

## 6. 로컬 실행 순서

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```

별도 터미널에서 품질 평가와 Streamlit 대시보드를 실행합니다.

```powershell
python -m quality.quality_pipeline
pytest -q
streamlit run dashboard/streamlit_appv2.py
```

## 7. Docker Compose 실행 순서

Docker Compose는 `.env` 파일을 참조하므로, 최초 1회 `.env.example`을 복사한 뒤 실행합니다.

```powershell
copy .env.example .env
docker compose -p qa -f docker-compose.yml up -d --build
```
