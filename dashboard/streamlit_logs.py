"""Streamlit 로그 조회 대시보드."""

import html
import re
from pathlib import Path

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = PROJECT_ROOT / "logs"
LOG_PATTERN = "ai_agent_quality_*.log"
LOG_LINE_RE = re.compile(
    r"^(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3}) "
    r"\| (?P<level>[A-Z]+) "
    r"\| (?P<logger>[^|]+) "
    r"\| (?P<message>.*)$"
)

LEVEL_ORDER = ["CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG"]
ERROR_LEVELS = {"CRITICAL", "ERROR"}
WARNING_LEVELS = {"WARNING"}

st.set_page_config(page_title="AI Agent 로그 조회", layout="wide")
st.title("AI Agent 로그 조회")

st.markdown(
    """
    <style>
    .log-card {
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        padding: 12px 14px;
        margin: 8px 0;
        background: #ffffff;
    }
    .log-card-error {
        border-left: 8px solid #dc2626;
        background: #fff1f2;
    }
    .log-card-warning {
        border-left: 8px solid #d97706;
        background: #fffbeb;
    }
    .log-card-info {
        border-left: 8px solid #2563eb;
        background: #eff6ff;
    }
    .log-meta {
        color: #4b5563;
        font-size: 0.86rem;
        margin-bottom: 6px;
    }
    .log-level-error {
        color: #b91c1c;
        font-weight: 800;
    }
    .log-level-warning {
        color: #b45309;
        font-weight: 800;
    }
    .log-level-info {
        color: #1d4ed8;
        font-weight: 800;
    }
    .log-message {
        color: #111827;
        font-weight: 650;
        overflow-wrap: anywhere;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def list_log_files() -> list[Path]:
    if not LOG_DIR.exists():
        return []
    return sorted(LOG_DIR.glob(LOG_PATTERN), reverse=True)


def parse_log_file(path: Path) -> list[dict]:
    rows = []
    current = None

    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line_no, raw_line in enumerate(f, start=1):
            line = raw_line.rstrip("\n")
            match = LOG_LINE_RE.match(line)

            if match:
                if current:
                    rows.append(current)

                data = match.groupdict()
                current = {
                    "file": path.name,
                    "line": line_no,
                    "timestamp": data["timestamp"],
                    "level": data["level"],
                    "logger": data["logger"].strip(),
                    "message": data["message"],
                    "detail": "",
                }
                continue

            if current:
                current["detail"] += line + "\n"
            elif line.strip():
                rows.append(
                    {
                        "file": path.name,
                        "line": line_no,
                        "timestamp": "",
                        "level": "UNKNOWN",
                        "logger": "",
                        "message": line,
                        "detail": "",
                    }
                )

    if current:
        rows.append(current)

    return rows


def load_logs(paths: list[Path]) -> pd.DataFrame:
    rows = []
    for path in paths:
        rows.extend(parse_log_file(path))

    if not rows:
        return pd.DataFrame(
            columns=["file", "line", "timestamp", "level", "logger", "message", "detail"]
        )

    df = pd.DataFrame(rows)
    df["datetime"] = pd.to_datetime(df["timestamp"], format="%Y-%m-%d %H:%M:%S,%f", errors="coerce")
    df["detail"] = df["detail"].fillna("").str.rstrip()
    return df.sort_values(["datetime", "file", "line"], ascending=[False, False, False])


def level_class(level: str) -> tuple[str, str]:
    if level in ERROR_LEVELS:
        return "log-card-error", "log-level-error"
    if level in WARNING_LEVELS:
        return "log-card-warning", "log-level-warning"
    return "log-card-info", "log-level-info"


def render_log_card(row: pd.Series) -> None:
    card_class, level_class_name = level_class(row["level"])
    detail_count = len(row["detail"].splitlines()) if row["detail"] else 0
    suffix = f" · 상세 {detail_count}줄" if detail_count else ""
    timestamp = html.escape(row["timestamp"] or "-")
    file_name = html.escape(row["file"])
    logger_name = html.escape(row["logger"] or "-")
    level = html.escape(row["level"])
    message = html.escape(row["message"])

    st.markdown(
        f"""
        <div class="log-card {card_class}">
            <div class="log-meta">
                {timestamp} · {file_name}:{row["line"]} · {logger_name}{suffix}
            </div>
            <div class="log-message">
                <span class="{level_class_name}">{level}</span>
                &nbsp;{message}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if row["detail"]:
        expanded = row["level"] in ERROR_LEVELS
        with st.expander("상세 로그", expanded=expanded):
            st.code(row["detail"], language="text")


log_files = list_log_files()
if not log_files:
    st.warning(f"`{LOG_DIR}` 폴더에 로그 파일이 없습니다. FastAPI 서버를 실행해 로그를 먼저 생성하세요.")
    st.stop()

selected_names = st.sidebar.multiselect(
    "로그 파일",
    options=[path.name for path in log_files],
    default=[log_files[0].name],
)
selected_paths = [path for path in log_files if path.name in selected_names]

df = load_logs(selected_paths)
if df.empty:
    st.warning("선택한 로그 파일에 표시할 로그가 없습니다.")
    st.stop()

available_levels = [level for level in LEVEL_ORDER if level in set(df["level"])]
other_levels = sorted(set(df["level"]) - set(available_levels))
level_options = available_levels + other_levels

selected_levels = st.sidebar.multiselect("로그 레벨", options=level_options, default=level_options)
keyword = st.sidebar.text_input("검색어", "")
show_errors_only = st.sidebar.checkbox("에러만 보기", value=False)
limit = st.sidebar.slider("표시 개수", min_value=10, max_value=300, value=80, step=10)

view_df = df[df["level"].isin(selected_levels)]

if show_errors_only:
    view_df = view_df[view_df["level"].isin(ERROR_LEVELS)]

if keyword.strip():
    needle = keyword.strip()
    view_df = view_df[
        view_df["message"].str.contains(needle, case=False, na=False)
        | view_df["detail"].str.contains(needle, case=False, na=False)
        | view_df["logger"].str.contains(needle, case=False, na=False)
    ]

total_count = len(df)
error_count = int(df["level"].isin(ERROR_LEVELS).sum())
warning_count = int(df["level"].isin(WARNING_LEVELS).sum())
info_count = int(df["level"].eq("INFO").sum())

col1, col2, col3, col4 = st.columns(4)
col1.metric("전체 로그", total_count)
col2.metric("에러", error_count)
col3.metric("경고", warning_count)
col4.metric("정보", info_count)

if error_count:
    latest_error = df[df["level"].isin(ERROR_LEVELS)].iloc[0]
    st.error(f"최근 에러: {latest_error['timestamp']} · {latest_error['message']}")

st.divider()
st.subheader("날짜별 로그 파일")
file_summary = (
    df.groupby("file")
    .agg(
        first_time=("datetime", "min"),
        last_time=("datetime", "max"),
        count=("level", "count"),
        errors=("level", lambda s: int(s.isin(ERROR_LEVELS).sum())),
        warnings=("level", lambda s: int(s.isin(WARNING_LEVELS).sum())),
    )
    .reset_index()
    .sort_values("file", ascending=False)
)
st.dataframe(file_summary, use_container_width=True, hide_index=True)

st.subheader("로그 목록")
if view_df.empty:
    st.info("필터 조건에 맞는 로그가 없습니다.")
else:
    for _, row in view_df.head(limit).iterrows():
        render_log_card(row)
