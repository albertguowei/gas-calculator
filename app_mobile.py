"""
气体质量计算器 - 移动端极简版
只需三个输入：体积、压力、温度
"""

import streamlit as st
import plotly.graph_objects as go

from hydrogen_calc import (
    calculate_mass_range,
    generate_pressure_curve,
    GAS_PROPERTIES,
    COOLPROP_AVAILABLE
)


# ============== 页面配置 ==============
st.set_page_config(
    page_title="气体质量计算器",
    page_icon="💨",
    layout="centered",
    initial_sidebar_state="collapsed"
)


# ============== 移动端样式 ==============
st.markdown("""
<style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    input[type="number"] {
        font-size: 22px !important;
        height: 50px !important;
    }
    
    .result-card {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        border-radius: 20px;
        padding: 25px;
        color: white;
        text-align: center;
        margin: 15px 0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }
    
    .result-value {
        font-size: 36px;
        font-weight: bold;
        margin: 10px 0;
    }
    
    .result-label {
        font-size: 16px;
        opacity: 0.9;
    }
</style>
""", unsafe_allow_html=True)


# ============== 标题 ==============
st.markdown("<h1 style='text-align:center; margin-bottom:10px;'>💨 气体质量计算器</h1>", unsafe_allow_html=True)

if COOLPROP_AVAILABLE:
    st.success("🔬 高精度模式")

# ============== 气体选择 ==============
st.markdown("**选择气体**")
col1, col2, col3 = st.columns(3)

if 'gas_type' not in st.session_state:
    st.session_state.gas_type = 'H2'

with col1:
    if st.button("氢气 H₂", use_container_width=True, type="primary" if st.session_state.gas_type=='H2' else "secondary"):
        st.session_state.gas_type = 'H2'

with col2:
    if st.button("甲烷 CH₄", use_container_width=True, type="primary" if st.session_state.gas_type=='CH4' else "secondary"):
        st.session_state.gas_type = 'CH4'

with col3:
    if st.button("氧气 O₂", use_container_width=True, type="primary" if st.session_state.gas_type=='O2' else "secondary"):
        st.session_state.gas_type = 'O2'

gas_type = st.session_state.gas_type
gas_info = GAS_PROPERTIES[gas_type]

st.markdown("---")

# ============== 三个输入 ==============
volume = st.number_input(
    "📦 容器体积 (升)",
    min_value=0.1,
    max_value=10000.0,
    value=50.0,
    step=10.0
)

pressure = st.slider(
    "💪 压力 (MPa)",
    min_value=0.1,
    max_value=100.0,
    value=20.0,
    step=0.5
)

temperature = st.slider(
    "🌡️ 温度 (°C)",
    min_value=-40.0,
    max_value=100.0,
    value=25.0,
    step=1.0
)

# ============== 计算结果 ==============
st.markdown("---")

result = calculate_mass_range(volume, pressure, temperature, gas_type)

st.markdown(f"""
<div class="result-card">
    <div class="result-label">{gas_info['formula']}质量</div>
    <div class="result-value">{result['mass_real_kg']:.4f} kg</div>
    <div class="result-label">{result['mass_real_kg']*1000:.1f} 克</div>
</div>
""", unsafe_allow_html=True)

col1, col2 = st.columns(2)
with col1:
    st.metric("压缩因子 Z", f"{result['compressibility_factor']:.4f}")
with col2:
    st.metric("理想气体偏差", f"{result['deviation_percent']:.1f}%")

# ============== 图表 ==============
st.markdown("---")
st.markdown("**质量 vs 压力曲线**")

pressure_data = generate_pressure_curve(volume, temperature, 1, 100, gas_type=gas_type)

fig = go.Figure()
fig.add_trace(go.Scatter(
    x=pressure_data['pressures_mpa'],
    y=pressure_data['masses_real_kg'],
    line=dict(color='#ff4b4b', width=3),
    fill='tozeroy',
    fillcolor='rgba(255, 75, 75, 0.15)'
))
fig.add_trace(go.Scatter(
    x=[pressure],
    y=[result['mass_real_kg']],
    mode='markers',
    marker=dict(size=18, color='#00ff00', symbol='star')
))

fig.update_layout(
    xaxis_title='压力 (MPa)',
    yaxis_title='质量 (kg)',
    height=300,
    margin=dict(l=10, r=10, t=10, b=10),
    showlegend=False,
    font=dict(size=14)
)

st.plotly_chart(fig, use_container_width=True)

# ============== 快速参考 ==============
st.markdown("---")
st.markdown("**快速参考**")

ref_data = []
for p in [10, 20, 35, 50, 70, 100]:
    r = calculate_mass_range(volume, p, temperature, gas_type)
    ref_data.append({"压力": f"{p} MPa", "质量": f"{r['mass_real_kg']:.3f} kg"})

st.dataframe(ref_data, use_container_width=True, hide_index=True)
