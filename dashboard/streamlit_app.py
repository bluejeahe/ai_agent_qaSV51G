from pathlib import Path
import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parents[1]
CSV_FILE = BASE_DIR / 'quality' / 'reports' / 'evaluation_result.csv'

st.set_page_config(page_title='AI Agent 품질 대시보드', layout='wide')
st.title('AI Agent 품질관리 대시보드')

if not CSV_FILE.exists():
    st.warning('아직 평가 결과가 없습니다. 먼저 `python -m quality.quality_pipeline`을 실행하세요.')
    st.stop()

df = pd.read_csv(CSV_FILE)
col1, col2, col3, col4 = st.columns(4)
col1.metric('총 테스트', len(df))
col2.metric('PASS 비율', f"{(df['result'].eq('PASS').mean()*100):.1f}%")
col3.metric('상태코드 일치율', f"{(df['status_pass'].mean()*100):.1f}%")
col4.metric('키워드 일치율', f"{(df['keyword_pass'].mean()*100):.1f}%")

st.subheader('케이스별 API 테스트 결과')
st.dataframe(df, use_container_width=True)

st.subheader('판정 분포')
st.bar_chart(df['result'].value_counts())
