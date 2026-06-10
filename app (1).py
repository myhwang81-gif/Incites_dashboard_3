import os
import glob
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px

# Resolve paths relative to THIS script, so it works regardless of the
# working directory Streamlit Cloud launches from.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------
# Page config
# ------------------------------------------------------------------
st.set_page_config(page_title="InCites 대학 연구성과 대시보드", layout="wide")

# ------------------------------------------------------------------
# Constants
# ------------------------------------------------------------------
HIGHLIGHT_NAME = "명지대학교"          # 강조 대학
COLOR_HIGHLIGHT = "#E8392A"            # 빨간색
COLOR_OTHER = "#93B8E0"                # 파란색 계열
COLOR_BG = "#F5F7FA"                   # 배경
COLOR_SIDEBAR = "#0D2B5E"              # 네이비
COLOR_MEAN = "#555555"                 # 평균선

DATA_PATH = "Incites_data_example.xlsx"

# Column names in the source file
COL_NAME = "대학명"
COL_DOCS = "논문수"
COL_CITED = "피인용논문비율"
COL_CNCI = "CNCI"

# ------------------------------------------------------------------
# Global styling (background, sidebar, font)
# ------------------------------------------------------------------
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300;400;500;700&display=swap');

html, body, [class*="css"], .stApp {{
    font-family: 'Noto Sans KR', sans-serif !important;
}}
.stApp {{ background-color: {COLOR_BG}; }}
section[data-testid="stSidebar"] {{ background-color: {COLOR_SIDEBAR}; }}
section[data-testid="stSidebar"] * {{ color: #FFFFFF !important; }}
.footnote {{
    color: #8A94A6;
    font-size: 0.78rem;
    border-top: 1px solid #D7DEE8;
    padding-top: 8px;
    margin-top: 28px;
    line-height: 1.5;
}}
h1, h2, h3 {{ color: #0D2B5E; }}
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------
# Data loading
# ------------------------------------------------------------------
@st.cache_data
def load_data():
    # 1) Try the exact expected filename next to this script
    path = os.path.join(BASE_DIR, DATA_PATH)
    # 2) If not found, auto-discover any .xlsx in the script's folder
    if not os.path.exists(path):
        candidates = sorted(glob.glob(os.path.join(BASE_DIR, "*.xlsx")))
        if not candidates:
            st.error(
                f"엑셀 파일을 찾을 수 없습니다. '{DATA_PATH}' 파일이 app.py와 같은 "
                f"폴더(저장소 루트)에 있는지, 파일명 철자·대소문자가 정확한지 확인하세요.\n\n"
                f"현재 폴더 내용: {os.listdir(BASE_DIR)}"
            )
            st.stop()
        path = candidates[0]

    # Use the first sheet rather than a hardcoded name
    df = pd.read_excel(path, sheet_name=0)
    df[COL_NAME] = df[COL_NAME].astype(str).str.strip()
    df[COL_DOCS] = pd.to_numeric(df[COL_DOCS], errors="coerce")
    df[COL_CITED] = pd.to_numeric(df[COL_CITED], errors="coerce")
    df[COL_CNCI] = pd.to_numeric(df[COL_CNCI], errors="coerce")
    return df.dropna(subset=[COL_NAME]).reset_index(drop=True)

df = load_data()

METRICS = {
    COL_DOCS: "논문수 (WoS Documents)",
    COL_CITED: "피인용논문비율 (% Docs Cited)",
    COL_CNCI: "CNCI (범주정규화 피인용지수)",
}
FMT = {COL_DOCS: ",.0f", COL_CITED: ".2%", COL_CNCI: ".2f"}

def color_list(names):
    return [COLOR_HIGHLIGHT if n == HIGHLIGHT_NAME else COLOR_OTHER for n in names]

def fmt_val(col, v):
    if col == COL_DOCS:
        return f"{v:,.0f}"
    if col == COL_CITED:
        return f"{v:.2%}"
    return f"{v:.2f}"

# ------------------------------------------------------------------
# Sidebar navigation
# ------------------------------------------------------------------
st.sidebar.markdown("## 📊 InCites 대시보드")
st.sidebar.markdown("Web of Science · 한국 대학 연구성과")
st.sidebar.markdown("---")
page = st.sidebar.radio(
    "페이지 선택",
    ["데이터 개요", "전체 순위", "심층 분석", "우리 대학 프로파일"],
)
st.sidebar.markdown("---")
st.sidebar.caption(f"강조 대학: {HIGHLIGHT_NAME}")

def footnote(text):
    st.markdown(f"<div class='footnote'>{text}</div>", unsafe_allow_html=True)

# ==================================================================
# PAGE 1 — 데이터 개요
# ==================================================================
if page == "데이터 개요":
    st.title("데이터 개요")
    st.markdown("Web of Science **InCites** 데이터셋 기반 한국 대학 연구성과 현황")

    c1, c2, c3 = st.columns(3)
    c1.metric("대학 수", f"{len(df)} 개교")
    c2.metric("평균 논문 수", f"{df[COL_DOCS].mean():,.0f} 편")
    c3.metric("평균 CNCI", f"{df[COL_CNCI].mean():.2f}")

    st.subheader("지표 설명")
    desc = pd.DataFrame({
        "지표": [COL_DOCS, COL_CITED, COL_CNCI],
        "설명": [
            "Web of Science에 등재된 총 논문(문헌) 수입니다. 연구 생산성의 규모를 나타냅니다.",
            "전체 논문 중 한 번 이상 피인용된 논문의 비율입니다. 연구의 활용·확산 정도를 나타냅니다.",
            "Category Normalized Citation Impact. 분야·연도·문헌유형을 정규화한 피인용 영향력 지수로, 1.0이 세계 평균입니다.",
        ],
        "단위/해석": ["정수 (편)", "비율 (0~1, %)", "1.0 = 세계 평균"],
    })
    st.table(desc)

    st.subheader("원본 데이터 미리보기")
    st.dataframe(
        df.style.format({COL_DOCS: "{:,.0f}", COL_CITED: "{:.2%}", COL_CNCI: "{:.2f}"}),
        use_container_width=True, height=420,
    )

    footnote("※ 출처: Web of Science InCites Dataset. CNCI 1.0은 전 세계 평균을 의미하며, "
             "1.0 이상이면 평균을 상회합니다. 피인용논문비율은 인용된 논문이 차지하는 비중입니다.")

# ==================================================================
# PAGE 2 — 전체 순위
# ==================================================================
elif page == "전체 순위":
    st.title("전체 순위")
    st.markdown("지표별 전체 대학 수평 막대 차트입니다. 탭으로 지표를 전환하세요.")

    tabs = st.tabs([METRICS[COL_DOCS], METRICS[COL_CITED], METRICS[COL_CNCI]])
    for tab, metric in zip(tabs, [COL_DOCS, COL_CITED, COL_CNCI]):
        with tab:
            d = df.sort_values(metric, ascending=True)
            mean_v = df[metric].mean()
            fig = go.Figure()
            fig.add_trace(go.Bar(
                y=d[COL_NAME], x=d[metric], orientation="h",
                marker_color=color_list(d[COL_NAME]),
                hovertemplate="%{y}<br>%{x:" + FMT[metric] + "}<extra></extra>",
            ))
            fig.add_vline(x=mean_v, line_dash="dash", line_color=COLOR_MEAN,
                          annotation_text=f"평균 {fmt_val(metric, mean_v)}",
                          annotation_position="top")
            fig.update_layout(
                height=820, margin=dict(l=10, r=20, t=40, b=10),
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                xaxis_title=METRICS[metric], yaxis_title="",
                font=dict(family="Noto Sans KR"),
            )
            if metric == COL_CITED:
                fig.update_xaxes(tickformat=".0%")
            st.plotly_chart(fig, use_container_width=True)

    footnote(f"※ 빨간색 막대는 강조 대학({HIGHLIGHT_NAME}), 파란색은 그 외 대학입니다. "
             "점선은 전체 평균을 나타냅니다. 출처: Web of Science InCites.")

# ==================================================================
# PAGE 3 — 심층 분석
# ==================================================================
elif page == "심층 분석":
    st.title("심층 분석")
    st.markdown("논문 규모(논문수)와 피인용논문비율 간의 관계 및 피인용논문비율 분포를 살펴봅니다.")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("논문수 vs 피인용논문비율 산점도")
        d = df.copy()
        d["색상"] = np.where(d[COL_NAME] == HIGHLIGHT_NAME, "강조", "기타")
        fig = px.scatter(
            d, x=COL_DOCS, y=COL_CITED, color="색상",
            color_discrete_map={"강조": COLOR_HIGHLIGHT, "기타": COLOR_OTHER},
            hover_name=COL_NAME,
        )
        fig.update_traces(marker=dict(size=12, line=dict(width=0.5, color="white")))
        fig.add_hline(y=df[COL_CITED].mean(), line_dash="dash", line_color=COLOR_MEAN,
                      annotation_text="피인용비율 평균")
        fig.add_vline(x=df[COL_DOCS].mean(), line_dash="dash", line_color=COLOR_MEAN,
                      annotation_text="논문수 평균")
        fig.update_layout(
            height=520, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Noto Sans KR"), legend_title_text="",
            xaxis_title="논문수", yaxis_title="피인용논문비율",
        )
        fig.update_yaxes(tickformat=".0%")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("피인용논문비율 분포 히스토그램")
        fig2 = go.Figure()
        fig2.add_trace(go.Histogram(x=df[COL_CITED], nbinsx=15, marker_color=COLOR_OTHER,
                                    opacity=0.85, name="대학 분포"))
        hv = df.loc[df[COL_NAME] == HIGHLIGHT_NAME, COL_CITED]
        if not hv.empty:
            fig2.add_vline(x=hv.iloc[0], line_color=COLOR_HIGHLIGHT, line_width=3,
                           annotation_text=f"{HIGHLIGHT_NAME} {hv.iloc[0]:.2%}",
                           annotation_position="top")
        fig2.add_vline(x=df[COL_CITED].mean(), line_dash="dash", line_color=COLOR_MEAN,
                       annotation_text=f"평균 {df[COL_CITED].mean():.2%}",
                       annotation_position="bottom")
        fig2.update_layout(
            height=520, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Noto Sans KR"), bargap=0.05,
            xaxis_title="피인용논문비율", yaxis_title="대학 수",
        )
        fig2.update_xaxes(tickformat=".0%")
        st.plotly_chart(fig2, use_container_width=True)

    footnote("※ 산점도의 사분면은 각 지표 평균선(점선)을 기준으로 나뉩니다. 우상단은 규모와 피인용 활용도가 모두 높은 영역입니다. "
             "히스토그램의 빨간 실선은 강조 대학의 위치입니다. 출처: Web of Science InCites.")

# ==================================================================
# PAGE 4 — 우리 대학 프로파일
# ==================================================================
else:
    st.title("우리 대학 프로파일")

    default_idx = int(df.index[df[COL_NAME] == HIGHLIGHT_NAME][0]) if (df[COL_NAME] == HIGHLIGHT_NAME).any() else 0
    target = st.selectbox("대학 선택", df[COL_NAME].tolist(), index=default_idx)
    row = df[df[COL_NAME] == target].iloc[0]

    st.subheader(f"📌 {target} — 지표별 순위 요약")
    c1, c2, c3 = st.columns(3)
    total = len(df)
    for col, container in [(COL_DOCS, c1), (COL_CITED, c2), (COL_CNCI, c3)]:
        rank = int(df[col].rank(ascending=False, method="min")[df[COL_NAME] == target].iloc[0])
        container.metric(METRICS[col], fmt_val(col, row[col]), f"{rank}위 / {total}개교")

    col_a, col_b = st.columns([1, 1.3])

    # ---- Radar chart (percentile-based) ----
    with col_a:
        st.subheader("레이더 차트 (백분위)")
        cats = [METRICS[COL_DOCS], METRICS[COL_CITED], METRICS[COL_CNCI]]
        pct = [df[c].rank(pct=True)[df[COL_NAME] == target].iloc[0] * 100
               for c in [COL_DOCS, COL_CITED, COL_CNCI]]
        fig = go.Figure()
        fig.add_trace(go.Scatterpolar(
            r=pct + [pct[0]], theta=cats + [cats[0]], fill="toself",
            line_color=COLOR_HIGHLIGHT if target == HIGHLIGHT_NAME else COLOR_OTHER,
            name=target,
        ))
        fig.update_layout(
            height=440, paper_bgcolor="rgba(0,0,0,0)",
            polar=dict(radialaxis=dict(range=[0, 100], ticksuffix="%")),
            font=dict(family="Noto Sans KR"), showlegend=False,
        )
        st.plotly_chart(fig, use_container_width=True)
        st.caption("각 지표를 전체 대학 대비 백분위(높을수록 우수)로 환산했습니다.")

    # ---- Top 20 comparison ----
    with col_b:
        st.subheader("상위 20개교 비교")
        metric_sel = st.selectbox("비교 지표", list(METRICS.keys()),
                                  format_func=lambda c: METRICS[c])
        top20 = df.sort_values(metric_sel, ascending=False).head(20)
        if target not in top20[COL_NAME].values:
            top20 = pd.concat([top20, df[df[COL_NAME] == target]])
        top20 = top20.sort_values(metric_sel, ascending=True)
        fig = go.Figure(go.Bar(
            y=top20[COL_NAME], x=top20[metric_sel], orientation="h",
            marker_color=color_list(top20[COL_NAME]),
            hovertemplate="%{y}<br>%{x:" + FMT[metric_sel] + "}<extra></extra>",
        ))
        fig.add_vline(x=df[metric_sel].mean(), line_dash="dash", line_color=COLOR_MEAN,
                      annotation_text="전체 평균")
        fig.update_layout(
            height=560, margin=dict(l=10, r=20, t=30, b=10),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Noto Sans KR"),
            xaxis_title=METRICS[metric_sel], yaxis_title="",
        )
        if metric_sel == COL_CITED:
            fig.update_xaxes(tickformat=".0%")
        st.plotly_chart(fig, use_container_width=True)

    footnote(f"※ 순위는 전체 {total}개교 대비 산정되었습니다. 레이더 차트는 절대값이 아닌 백분위 기준입니다. "
             f"선택 대학이 상위 20위 밖이면 비교 차트에 추가로 표시됩니다. 출처: Web of Science InCites.")
