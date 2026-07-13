# AI Agent Quality Monitoring Platform

프로젝트 실행 기준 문서입니다. Streamlit 실행 파일은 `dashboard/streamlit_appv2.py`입니다.

## 주요 실행 명령

```powershell
uvicorn app.main:app --reload
python -m quality.quality_pipeline
pytest -q
streamlit run dashboard/streamlit_appv2.py
```

## Docker Compose

```powershell
copy .env.example .env
docker compose -p qa -f docker-compose.yml up -d --build
```
