"""
气体质量计算器 - Web 应用
基于 Streamlit 框架
支持氢气、甲烷、氧气

运行方式:
    streamlit run app.py
"""

import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

from hydrogen_calc import (
    calculate_mass_range,
    generate_pressure_curve,
    generate_temperature_curve,
    STANDARD_CONTAINERS,
    GAS_PROPERTIES,
    SUPPORTED_GASES,
    ideal_gas_mass,
    real_gas_mass,
    COOLPROP_AVAILABLE
)


# ============== 页面配置 ==============
st.set_page_config(
    page_title="气体质量计算器",
    page_icon="💨",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============== 样式设置 ==============
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
    }
    .highlight {
        color: #ff4b4b;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)


# ============== 侧边栏 - 参数输入 ==============
with st.sidebar:
    st.header("🔧 参数设置")
    
    # 气体选择
    gas_options = {GAS_PROPERTIES[g]["display_name"]: g for g in SUPPORTED_GASES}
    selected_gas_name = st.selectbox(
        "选择气体类型",
        options=list(gas_options.keys()),
        index=0
    )
    gas_type = gas_options[selected_gas_name]
    gas_info = GAS_PROPERTIES[gas_type]
    
    # 容器选择
    container_type = st.selectbox(
        "选择容器类型",
        options=list(STANDARD_CONTAINERS.keys()),
        index=1
    )
    
    # 根据容器类型设置默认值
    container_info = STANDARD_CONTAINERS[container_type]
    
    if container_type == "自定义":
        col1, col2 = st.columns(2)
        with col1:
            volume = st.number_input(
                "体积 (升)",
                min_value=0.1,
                max_value=10000.0,
                value=50.0,
                step=1.0
            )
        with col2:
            max_pressure = st.number_input(
                "最大压力 (MPa)",
                min_value=0.1,
                max_value=100.0,
                value=20.0,
                step=1.0
            )
    else:
        volume = container_info["volume_liters"]
        max_pressure = container_info["max_pressure_mpa"]
        st.info(f"📏 体积: {volume} L | 最大压力: {max_pressure} MPa")
        
        # 允许微调
        volume = st.number_input(
            "调整体积 (升)",
            min_value=0.1,
            max_value=10000.0,
            value=float(volume),
            step=1.0
        )
    
    st.divider()
    
    # 工况参数
    st.subheader("📊 工况参数")
    
    pressure = st.slider(
        "压力 (MPa)",
        min_value=0.1,
        max_value=100.0,
        value=10.0,
        step=0.1
    )
    
    temperature = st.slider(
        "温度 (°C)",
        min_value=-40.0,
        max_value=100.0,
        value=25.0,
        step=1.0,
        help="环境温度，影响氢气密度"
    )
    
    st.divider()
    
    # 图表设置
    st.subheader("📈 图表范围")
    chart_pressure_max = st.number_input(
        "压力范围上限 (MPa)",
        min_value=1.0,
        max_value=100.0,
        value=min(100.0, float(max_pressure)),
        step=5.0
    )


# ============== 主页面 ==============
st.markdown(f"<h1 class='main-header'>💨 {gas_info['display_name']}质量计算器</h1>", unsafe_allow_html=True)
st.markdown(f"计算在不同压力和温度下，容器可以储存的{gas_info['formula']}质量")

# 计算方法状态
if COOLPROP_AVAILABLE:
    st.success("🔬 **高精度模式**: 使用 CoolProp (NIST REFPROP) 计算引擎，偏差 <0.1%")
else:
    st.warning("⚠️ **标准模式**: 使用 Peng-Robinson 状态方程，偏差 ~5%。安装 CoolProp 可获得更高精度。")

# ============== 计算结果 ==============
result = calculate_mass_range(volume, pressure, temperature, gas_type)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="真实气体质量",
        value=f"{result['mass_real_kg']:.4f} kg",
        delta=f"约 {result['mass_real_kg']*1000:.1f} g"
    )

with col2:
    st.metric(
        label="理想气体质量",
        value=f"{result['mass_ideal_kg']:.4f} kg"
    )

with col3:
    st.metric(
        label="压缩因子 Z",
        value=f"{result['compressibility_factor']:.4f}",
        delta="Z=1 为理想气体"
    )

with col4:
    st.metric(
        label="理想气体偏差",
        value=f"{result['deviation_percent']:.2f}%",
        delta="真实 vs 理想"
    )

# 显示计算方法
st.caption(f"📊 计算方法: {result['method']}")

st.divider()

# ============== 物理说明 ==============
with st.expander("📖 计算原理说明"):
    method_desc = "CoolProp (NIST REFPROP 高精度状态方程)" if COOLPROP_AVAILABLE else "Peng-Robinson 状态方程"
    st.markdown(f"""
    ### 状态方程
    
    **理想气体方程:**
    $$PV = nRT$$
    
    **真实气体方程:**
    $$PV = ZnRT$$
    
    其中 Z 为压缩因子，通过 {method_desc} 计算。
    
    ### {gas_info['formula']}物性参数 (NIST标准)
    - 摩尔质量: {gas_info['molar_mass']*1000:.4f} g/mol
    - 临界温度: {gas_info['critical_temp']:.3f} K ({gas_info['critical_temp']-273.15:.2f}°C)
    - 临界压力: {gas_info['critical_pressure']/1e6:.4f} MPa
    
    ### 压缩因子说明
    - Z > 1: 气体比理想气体"更难压缩"（分子间斥力占主导）
    - Z < 1: 气体比理想气体"更容易压缩"（分子间引力占主导）
    - Z = 1: 理想气体行为
    
    ### 计算精度
    - **CoolProp 模式**: 与 NIST 数据偏差 <0.1%
    - **Peng-Robinson 模式**: 偏差 ~5%（氢气等量子气体偏差更大）
    """)

# ============== 可视化图表 ==============
st.subheader("📊 趋势分析")

# 生成数据
pressure_data = generate_pressure_curve(volume, temperature, 1, chart_pressure_max, gas_type=gas_type)
temp_data = generate_temperature_curve(volume, pressure, -40, 100, gas_type=gas_type)

# 创建子图
fig = make_subplots(
    rows=2, cols=2,
    subplot_titles=(
        f'压力 vs {gas_info["formula"]}质量',
        '压力 vs 压缩因子',
        f'温度 vs {gas_info["formula"]}质量',
        '温度 vs 压缩因子'
    ),
    vertical_spacing=0.15,
    horizontal_spacing=0.1
)

# 图1: 压力-质量曲线
fig.add_trace(
    go.Scatter(
        x=pressure_data['pressures_mpa'],
        y=pressure_data['masses_ideal_kg'],
        name='理想气体',
        line=dict(color='#1f77b4', dash='dash'),
        showlegend=True
    ),
    row=1, col=1
)

fig.add_trace(
    go.Scatter(
        x=pressure_data['pressures_mpa'],
        y=pressure_data['masses_real_kg'],
        name='真实气体',
        line=dict(color='#ff4b4b', width=2),
        showlegend=True
    ),
    row=1, col=1
)

# 标记当前工况点
fig.add_trace(
    go.Scatter(
        x=[pressure],
        y=[result['mass_real_kg']],
        mode='markers',
        marker=dict(size=12, color='green', symbol='star'),
        name='当前工况',
        showlegend=True
    ),
    row=1, col=1
)

# 图2: 压力-压缩因子曲线
fig.add_trace(
    go.Scatter(
        x=pressure_data['pressures_mpa'],
        y=pressure_data['compressibility_factors'],
        name='Z',
        line=dict(color='#2ca02c', width=2),
        showlegend=False
    ),
    row=1, col=2
)

fig.add_hline(
    y=1.0,
    line_dash="dash",
    line_color="gray",
    annotation_text="理想气体 Z=1",
    row=1, col=2
)

# 图3: 温度-质量曲线
fig.add_trace(
    go.Scatter(
        x=temp_data['temperatures_celsius'],
        y=temp_data['masses_ideal_kg'],
        name='理想气体',
        line=dict(color='#1f77b4', dash='dash'),
        showlegend=False
    ),
    row=2, col=1
)

fig.add_trace(
    go.Scatter(
        x=temp_data['temperatures_celsius'],
        y=temp_data['masses_real_kg'],
        name='真实气体',
        line=dict(color='#ff4b4b', width=2),
        showlegend=False
    ),
    row=2, col=1
)

# 标记当前温度点
fig.add_trace(
    go.Scatter(
        x=[temperature],
        y=[result['mass_real_kg']],
        mode='markers',
        marker=dict(size=12, color='green', symbol='star'),
        showlegend=False
    ),
    row=2, col=1
)

# 图4: 温度-压缩因子曲线
fig.add_trace(
    go.Scatter(
        x=temp_data['temperatures_celsius'],
        y=temp_data['compressibility_factors'],
        name='Z',
        line=dict(color='#2ca02c', width=2),
        showlegend=False
    ),
    row=2, col=2
)

fig.add_hline(
    y=1.0,
    line_dash="dash",
    line_color="gray",
    row=2, col=2
)

# 更新布局
fig.update_xaxes(title_text="压力 (MPa)", row=1, col=1)
fig.update_xaxes(title_text="压力 (MPa)", row=1, col=2)
fig.update_xaxes(title_text="温度 (°C)", row=2, col=1)
fig.update_xaxes(title_text="温度 (°C)", row=2, col=2)

fig.update_yaxes(title_text="质量 (kg)", row=1, col=1)
fig.update_yaxes(title_text="压缩因子 Z", row=1, col=2)
fig.update_yaxes(title_text="质量 (kg)", row=2, col=1)
fig.update_yaxes(title_text="压缩因子 Z", row=2, col=2)

fig.update_layout(
    height=700,
    showlegend=True,
    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="right",
        x=1
    )
)

st.plotly_chart(fig, use_container_width=True)

# ============== 批量计算表 ==============
st.subheader("📋 批量计算")

col1, col2 = st.columns(2)

with col1:
    st.markdown("**不同压力下的质量**")
    pressure_table_data = []
    for p in [1, 5, 10, 15, 20, 35, 50, 70, 87.5, 100]:
        if p <= chart_pressure_max:
            r = calculate_mass_range(volume, p, temperature, gas_type)
            pressure_table_data.append({
                "压力 (MPa)": p,
                "理想气体 (kg)": f"{r['mass_ideal_kg']:.4f}",
                "真实气体 (kg)": f"{r['mass_real_kg']:.4f}",
                "压缩因子 Z": f"{r['compressibility_factor']:.4f}",
                "偏差 (%)": f"{r['deviation_percent']:.2f}"
            })
    st.dataframe(pressure_table_data, use_container_width=True, hide_index=True)

with col2:
    st.markdown("**不同温度下的质量**")
    temp_table_data = []
    for t in [-40, -20, 0, 15, 25, 40, 60, 80, 100]:
        r = calculate_mass_range(volume, pressure, t, gas_type)
        temp_table_data.append({
            "温度 (°C)": t,
            "理想气体 (kg)": f"{r['mass_ideal_kg']:.4f}",
            "真实气体 (kg)": f"{r['mass_real_kg']:.4f}",
            "压缩因子 Z": f"{r['compressibility_factor']:.4f}",
            "偏差 (%)": f"{r['deviation_percent']:.2f}"
        })
    st.dataframe(temp_table_data, use_container_width=True, hide_index=True)

# ============== 页脚 ==============
st.divider()
footer_method = "CoolProp (NIST REFPROP)" if COOLPROP_AVAILABLE else "Peng-Robinson 状态方程"
st.markdown(f"""
<div style="text-align: center; color: #888;">
    <small>💡 提示：高压下真实气体与理想气体偏差显著，建议使用真实气体方程计算</small><br>
    <small>计算引擎: {footer_method} | 支持氢气(H₂)、甲烷(CH₄)、氧气(O₂) | 气体质量计算器 v3.0</small>
</div>
""", unsafe_allow_html=True)
