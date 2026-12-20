# physics
import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

# 페이지 기본 설정
st.set_page_config(page_title="초음파 정상파 억제 시뮬레이션", layout="centered")

st.title("초음파 경계면 정상파 형성 및 진동수 변조 억제 시뮬레이션")
st.markdown("""
**20605 김서연 — 역학과 에너지 후속 탐구**  
입사파와 경계면 반사파가 중첩될 때 발생하는 정상파(국소 과열)가  
무작위 진동수 변조(Random Frequency Modulation)를 통해 어떻게 억제되는지 확인하는 시뮬레이션입니다.
""")

# 사이드바에서 물리 변수 조절
st.sidebar.header("물리 변수 설정")
reflection = st.sidebar.slider("경계면 반사율 (R)", 0.0, 1.0, 0.8, 0.05)
freq_base = st.sidebar.slider("기본 진동수 (상대값 f₀)", 1.0, 5.0, 2.0, 0.5)
delta_f = st.sidebar.slider("무작위 진동수 변조 폭 (Δf)", 0.0, 1.5, 0.6, 0.1)
n_samples = st.sidebar.slider("시간 평균 샘플 수", 20, 200, 100, 20)

# 공간 좌표 설정 (0: 입사 시작점, 10: 뼈 경계면)
x = np.linspace(0, 10, 500)
L = 10.0  # 경계면 위치
v = 1.0   # 파동의 속력 (단순화)

# 1. 단일 진동수 (정상파 형성)
k0 = 2 * np.pi * freq_base / v
# 시간 평균 에너지 밀도 ∝ <(y_in + y_ref)^2>
# 고정된 진동수에서 입사파와 반사파의 합성 진폭 제곱의 시간 평균
t_vals = np.linspace(0, 2 * np.pi, 60)
energy_single = np.zeros_like(x)
for t in t_vals:
    y_in = np.sin(k0 * x - 2 * np.pi * freq_base * t)
    y_ref = reflection * np.sin(k0 * (2 * L - x) - 2 * np.pi * freq_base * t)
    energy_single += (y_in + y_ref) ** 2
energy_single /= len(t_vals)

# 2. 무작위 진동수 변조 (정상파 억제)
np.random.seed(42)
energy_mod = np.zeros_like(x)
for _ in range(n_samples):
    f_rand = freq_base + np.random.uniform(-delta_f, delta_f)
    k_rand = 2 * np.pi * f_rand / v
    phase = np.random.uniform(0, 2 * np.pi)
    # 임의 시점의 합성파 에너지
    y_in = np.sin(k_rand * x - phase)
    y_ref = reflection * np.sin(k_rand * (2 * L - x) - phase)
    energy_mod += (y_in + y_ref) ** 2
energy_mod /= n_samples

# 정량적 지표 계산 (최대 에너지와 최소 에너지의 차이 = 정상파 강도)
sw_single = np.max(energy_single) - np.min(energy_single)
sw_mod = np.max(energy_mod) - np.min(energy_mod)
reduction_pct = (1 - sw_mod / sw_single) * 100 if sw_single > 0 else 0

# 결과 수치 표시
col1, col2, col3 = st.columns(3)
col1.metric("단일 진동수 에너지 편차", f"{sw_single:.2f}")
col2.metric("진동수 변조 에너지 편차", f"{sw_mod:.2f}")
col3.metric("정상파 편차 감소율", f"{reduction_pct:.1f}%")

# 그래프 그리기
# --- 그래프 한글 표시 및 번역 버전 출력 ---
import matplotlib.font_manager as fm

for font_name in ["Malgun Gothic", "NanumGothic", "AppleGothic", "Noto Sans CJK KR", "DejaVu Sans"]:
    if any(font_name.lower() in f.name.lower() for f in fm.fontManager.ttflist):
        plt.rcParams["font.family"] = font_name
        break
plt.rcParams["axes.unicode_minus"] = False

# 기존 ax.set_title / ax.set_xlabel / ax.set_ylabel / ax.legend 부분을 아래로 교체
ax.set_title("초음파 정상파 분포 비교 (억제 전 vs 억제 후)")
ax.set_xlabel("위치 (mm)")
ax.set_ylabel("상대 진폭 / 에너지")

# 범례(legend) 라벨이 있다면 아래처럼 한글로 지정
handles, labels = ax.get_legend_handles_labels()
label_map = {
    "Standing Wave": "정상파 (억제 전)",
    "Before": "정상파 (억제 전)",
    "Suppressed": "정상파 (억제 후)",
    "After": "정상파 (억제 후)",
    "Incident": "입사파",
    "Reflected": "반사파",
}
new_labels = [label_map.get(lbl, lbl) for lbl in labels]
if handles:
    ax.legend(handles, new_labels, loc="best")

st.pyplot(fig)
# --- 그래프 아래 빨간선 / 파란선 한글 설명 ---
st.markdown(
    """
    <div style="display:flex; gap:16px; flex-wrap:wrap; margin-top:8px; font-size:0.95rem;">
      <div style="flex:1; min-width:240px; border-left:4px solid #e74c3c; padding:6px 10px;">
        <strong>빨간선 (억제 전 정상파)</strong>: 단일 진동수 입사파와 경계면 반사파가 겹쳐 생긴 정상파입니다. 봉우리(배)가 높을수록 국소 과열 위험이 큽니다.
      </div>
      <div style="flex:1; min-width:240px; border-left:4px solid #2980b9; padding:6px 10px;">
        <strong>파란선 (억제 후)</strong>: 같은 조건에서 진동수를 무작위로 변조해 정상파를 억제한 결과입니다. 선이 낮고 평평해질수록 과열이 줄어든 것입니다.
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

