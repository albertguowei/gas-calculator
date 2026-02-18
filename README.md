# 气体质量计算器

计算在不同压力和温度下，容器可以储存的气体质量。支持氢气、甲烷、氧气。

## 功能特性

- ✅ **高精度计算**: 使用 CoolProp (NIST REFPROP) 状态方程，与 NIST 数据偏差 <0.1%
- ✅ **多气体支持**: 氢气(H₂)、甲烷(CH₄)、氧气(O₂)
- ✅ **理想气体对比**: 同时显示理想气体计算结果作为参考
- ✅ **可视化图表**: 压力-质量曲线、温度-质量曲线、压缩因子变化
- ✅ **预设容器**: 常用储气容器参数预设
- ✅ **批量计算**: 快速查看不同工况下的质量变化

## 在线访问

部署在 Streamlit Cloud: [gas-calculator.streamlit.app](https://gas-calculator.streamlit.app)

## 本地运行

### 安装依赖

```bash
pip install -r requirements.txt
```

### 运行应用

```bash
streamlit run app.py
```

应用将在浏览器中打开，默认地址：http://localhost:8501

## 计算原理

### 状态方程

**理想气体方程:**
```
PV = nRT
```

**真实气体方程:**
```
PV = ZnRT
```

其中 Z 为压缩因子。

### 计算引擎

| 模式 | 方法 | 精度 |
|------|------|------|
| 高精度模式 | CoolProp (NIST REFPROP) | <0.1% |
| 标准模式 | Peng-Robinson | ~5% |

### 气体物性参数 (NIST标准)

| 气体 | 摩尔质量 (g/mol) | 临界温度 (K) | 临界压力 (MPa) |
|------|------------------|--------------|----------------|
| H₂ | 2.01588 | 33.145 | 1.2964 |
| CH₄ | 16.0428 | 190.564 | 4.5992 |
| O₂ | 31.9988 | 154.581 | 5.0430 |

### 压缩因子说明

- **Z > 1**: 气体比理想气体"更难压缩"（如高压氢气）
- **Z < 1**: 气体比理想气体"更容易压缩"（如高压甲烷）
- **Z = 1**: 理想气体行为

## 示例

50L 气瓶，20 MPa，25°C:

| 气体 | 理想气体 | 真实气体 | 压缩因子 Z |
|------|----------|----------|------------|
| H₂ | 0.813 kg | 0.724 kg | 1.123 |
| CH₄ | 6.472 kg | 7.855 kg | 0.824 |
| O₂ | 12.909 kg | 13.638 kg | 0.947 |

## 文件结构

```
hydrogen-calculator/
├── app.py              # Streamlit 网页应用
├── hydrogen_calc.py    # 核心计算模块
├── requirements.txt    # Python 依赖
├── .gitignore          # Git 忽略文件
└── README.md           # 说明文档
```

## 参考

- [NIST Chemistry WebBook](https://webbook.nist.gov/chemistry/)
- [CoolProp Documentation](http://www.coolprop.org/)
- Leachman, J.W., et al. "Fundamental Equations of State for Parahydrogen, Normal Hydrogen, and Orthohydrogen." J. Phys. Chem. Ref. Data, 2009.
