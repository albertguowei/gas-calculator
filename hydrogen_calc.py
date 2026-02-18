"""
气体质量计算模块
支持两种计算模式:
1. CoolProp (NIST REFPROP) - 高精度，偏差 <0.1%
2. Peng-Robinson - 通用状态方程，偏差 ~5%

支持多种气体：氢气、甲烷、氧气
"""

import numpy as np
from typing import Tuple, Optional

try:
    import CoolProp
    from CoolProp.CoolProp import PropsSI
    COOLPROP_AVAILABLE = True
except ImportError:
    COOLPROP_AVAILABLE = False


# ============== 通用气体常数 ==============
R_GAS = 8.314  # J/(mol·K) 通用气体常数


# ============== 气体物性参数 ==============
# CoolProp流体名称映射
COOLPROP_FLUIDS = {
    "H2": "Hydrogen",
    "CH4": "Methane",
    "O2": "Oxygen"
}

# 格式: {气体名称: {molar_mass, critical_temp, critical_pressure, acentric_factor, display_name}}
GAS_PROPERTIES = {
    "H2": {
        "molar_mass": 2.01588e-3,       # kg/mol 氢气摩尔质量 (NIST)
        "critical_temp": 33.145,        # K 临界温度 (NIST)
        "critical_pressure": 1.2964e6,  # Pa 临界压力 (NIST)
        "acentric_factor": -0.219,      # 偏心因子 (NIST)
        "display_name": "氢气 (H₂)",
        "formula": "H₂"
    },
    "CH4": {
        "molar_mass": 16.0428e-3,       # kg/mol 甲烷摩尔质量
        "critical_temp": 190.564,       # K 临界温度
        "critical_pressure": 4.5992e6,  # Pa 临界压力
        "acentric_factor": 0.0115,      # 偏心因子
        "display_name": "甲烷 (CH₄)",
        "formula": "CH₄"
    },
    "O2": {
        "molar_mass": 31.9988e-3,       # kg/mol 氧气摩尔质量
        "critical_temp": 154.581,       # K 临界温度
        "critical_pressure": 5.0430e6,  # Pa 临界压力
        "acentric_factor": 0.0222,      # 偏心因子
        "display_name": "氧气 (O₂)",
        "formula": "O₂"
    }
}

# 支持的气体列表
SUPPORTED_GASES = list(GAS_PROPERTIES.keys())


# ============== CoolProp 高精度计算 ==============

def coolprop_density(
    pressure_mpa: float,
    temperature_celsius: float,
    gas_type: str = "H2"
) -> Tuple[float, float]:
    """
    使用 CoolProp (NIST REFPROP) 计算气体密度
    
    Args:
        pressure_mpa: 压力 (MPa)
        temperature_celsius: 温度 (摄氏度)
        gas_type: 气体类型 ("H2", "CH4", "O2")
    
    Returns:
        (密度 kg/m³, 压缩因子 Z)
    """
    if not COOLPROP_AVAILABLE:
        raise RuntimeError("CoolProp 未安装，无法使用高精度计算")
    
    if gas_type not in COOLPROP_FLUIDS:
        raise ValueError(f"不支持的气体类型: {gas_type}")
    
    fluid = COOLPROP_FLUIDS[gas_type]
    P = pressure_mpa * 1e6  # MPa -> Pa
    T = temperature_celsius + 273.15  # °C -> K
    
    try:
        # 使用 CoolProp 计算密度
        density = PropsSI('D', 'P', P, 'T', T, fluid)  # kg/m³
        
        # 计算压缩因子 Z
        # Z = P * M / (rho * R * T)
        M = GAS_PROPERTIES[gas_type]["molar_mass"]
        Z = P * M / (density * R_GAS * T)
        
        return density, Z
    
    except Exception as e:
        raise RuntimeError(f"CoolProp 计算失败: {e}")


def coolprop_mass(
    volume_liters: float,
    pressure_mpa: float,
    temperature_celsius: float,
    gas_type: str = "H2"
) -> Tuple[float, float]:
    """
    使用 CoolProp (NIST REFPROP) 计算气体质量
    
    Args:
        volume_liters: 容器体积 (升)
        pressure_mpa: 压力 (MPa)
        temperature_celsius: 温度 (摄氏度)
        gas_type: 气体类型 ("H2", "CH4", "O2")
    
    Returns:
        (气体质量 kg, 压缩因子 Z)
    """
    density, Z = coolprop_density(pressure_mpa, temperature_celsius, gas_type)
    volume_m3 = volume_liters * 1e-3  # L -> m³
    mass = density * volume_m3
    return mass, Z


def ideal_gas_mass(
    volume_liters: float, 
    pressure_mpa: float, 
    temperature_celsius: float,
    gas_type: str = "H2"
) -> float:
    """
    使用理想气体状态方程计算气体质量
    
    PV = nRT
    
    Args:
        volume_liters: 容器体积 (升)
        pressure_mpa: 压力 (MPa)
        temperature_celsius: 温度 (摄氏度)
        gas_type: 气体类型 ("H2", "CH4", "O2")
    
    Returns:
        气体质量 (kg)
    """
    if gas_type not in GAS_PROPERTIES:
        raise ValueError(f"不支持的气体类型: {gas_type}. 支持的类型: {SUPPORTED_GASES}")
    
    gas = GAS_PROPERTIES[gas_type]
    
    # 单位转换
    V = volume_liters * 1e-3  # 升转立方米
    P = pressure_mpa * 1e6    # MPa转帕斯卡
    T = temperature_celsius + 273.15  # 摄氏度转开尔文
    
    # 理想气体方程: n = PV / RT
    n_moles = (P * V) / (R_GAS * T)
    
    # 质量计算
    mass_kg = n_moles * gas["molar_mass"]
    
    return mass_kg


def peng_robinson_compressibility(
    pressure_mpa: float,
    temperature_celsius: float,
    gas_type: str = "H2",
    max_iterations: int = 100,
    tolerance: float = 1e-8
) -> float:
    """
    使用 Peng-Robinson 状态方程计算气体的压缩因子 Z
    
    Args:
        pressure_mpa: 压力 (MPa)
        temperature_celsius: 温度 (摄氏度)
        gas_type: 气体类型 ("H2", "CH4", "O2")
        max_iterations: 最大迭代次数
        tolerance: 收敛容差
    
    Returns:
        压缩因子 Z
    """
    if gas_type not in GAS_PROPERTIES:
        raise ValueError(f"不支持的气体类型: {gas_type}. 支持的类型: {SUPPORTED_GASES}")
    
    gas = GAS_PROPERTIES[gas_type]
    
    # 单位转换
    P = pressure_mpa * 1e6  # MPa -> Pa
    T = temperature_celsius + 273.15  # °C -> K
    
    Tc = gas["critical_temp"]
    Pc = gas["critical_pressure"]
    omega = gas["acentric_factor"]
    
    # Peng-Robinson 参数
    a = 0.45724 * (R_GAS ** 2) * (Tc ** 2) / Pc
    b = 0.07780 * R_GAS * Tc / Pc
    
    # 温度修正系数
    Tr = T / Tc
    
    # 防止 Tr <= 0 的情况
    if Tr <= 0:
        return 1.0
    
    kappa = 0.37464 + 1.54226 * omega - 0.26992 * (omega ** 2)
    alpha = (1 + kappa * (1 - np.sqrt(Tr))) ** 2
    
    # 无量纲参数
    A = a * alpha * P / (R_GAS ** 2 * T ** 2)
    B = b * P / (R_GAS * T)
    
    # 求解三次方程: Z³ - (1-B)Z² + (A-3B²-2B)Z - (AB-B²-B³) = 0
    # 使用 numpy.roots 求解
    coefficients = [
        1,  # Z³
        -(1 - B),  # Z²
        (A - 3 * B**2 - 2 * B),  # Z
        -(A * B - B**2 - B**3)  # 常数项
    ]
    
    roots = np.roots(coefficients)
    
    # 选择实数根中最大的那个（气相）
    real_roots = [r.real for r in roots if abs(r.imag) < 1e-10]
    
    if not real_roots:
        # 如果没有实数根，使用理想气体近似
        return 1.0
    
    # 对于气体，通常取最大的实数根
    Z = max(real_roots)
    
    # 确保压缩因子为正
    if Z <= 0:
        Z = 1.0
    
    return Z


def pr_mass(
    volume_liters: float,
    pressure_mpa: float,
    temperature_celsius: float,
    gas_type: str = "H2"
) -> Tuple[float, float]:
    """
    使用 Peng-Robinson 状态方程计算气体质量
    
    Args:
        volume_liters: 容器体积 (升)
        pressure_mpa: 压力 (MPa)
        temperature_celsius: 温度 (摄氏度)
        gas_type: 气体类型 ("H2", "CH4", "O2")
    
    Returns:
        (气体质量 kg, 压缩因子 Z)
    """
    if gas_type not in GAS_PROPERTIES:
        raise ValueError(f"不支持的气体类型: {gas_type}")
    
    gas = GAS_PROPERTIES[gas_type]
    Z = peng_robinson_compressibility(pressure_mpa, temperature_celsius, gas_type)
    
    V = volume_liters * 1e-3
    P = pressure_mpa * 1e6
    T = temperature_celsius + 273.15
    
    n_moles = (P * V) / (Z * R_GAS * T)
    mass_kg = n_moles * gas["molar_mass"]
    
    return mass_kg, Z


def real_gas_mass(
    volume_liters: float,
    pressure_mpa: float,
    temperature_celsius: float,
    gas_type: str = "H2",
    method: str = "auto"
) -> Tuple[float, float, str]:
    """
    计算真实气体质量（自动选择最佳方法）
    
    Args:
        volume_liters: 容器体积 (升)
        pressure_mpa: 压力 (MPa)
        temperature_celsius: 温度 (摄氏度)
        gas_type: 气体类型 ("H2", "CH4", "O2")
        method: 计算方法 ("auto", "coolprop", "pr")
    
    Returns:
        (气体质量 kg, 压缩因子 Z, 使用的方法名)
    """
    if method == "auto":
        method = "coolprop" if COOLPROP_AVAILABLE else "pr"
    
    if method == "coolprop":
        if not COOLPROP_AVAILABLE:
            raise RuntimeError("CoolProp 未安装")
        mass, Z = coolprop_mass(volume_liters, pressure_mpa, temperature_celsius, gas_type)
        return mass, Z, "CoolProp (NIST REFPROP)"
    elif method == "pr":
        mass, Z = pr_mass(volume_liters, pressure_mpa, temperature_celsius, gas_type)
        return mass, Z, "Peng-Robinson"
    else:
        raise ValueError(f"未知的计算方法: {method}")


def calculate_mass_range(
    volume_liters: float,
    pressure_mpa: float,
    temperature_celsius: float,
    gas_type: str = "H2",
    method: str = "auto"
) -> dict:
    """
    计算气体质量（理想气体和真实气体对比）
    
    Args:
        volume_liters: 容器体积 (升)
        pressure_mpa: 压力 (MPa)
        temperature_celsius: 温度 (摄氏度)
        gas_type: 气体类型 ("H2", "CH4", "O2")
        method: 计算方法 ("auto", "coolprop", "pr")
    
    Returns:
        包含计算结果的字典
    """
    mass_ideal = ideal_gas_mass(volume_liters, pressure_mpa, temperature_celsius, gas_type)
    mass_real, Z, method_used = real_gas_mass(volume_liters, pressure_mpa, temperature_celsius, gas_type, method)
    
    gas = GAS_PROPERTIES[gas_type]
    
    return {
        'mass_ideal_kg': mass_ideal,
        'mass_real_kg': mass_real,
        'compressibility_factor': Z,
        'deviation_percent': abs(mass_real - mass_ideal) / mass_ideal * 100 if mass_ideal > 0 else 0,
        'gas_name': gas["display_name"],
        'gas_formula': gas["formula"],
        'method': method_used,
        'coolprop_available': COOLPROP_AVAILABLE
    }


def generate_pressure_curve(
    volume_liters: float,
    temperature_celsius: float,
    pressure_min: float = 0.1,
    pressure_max: float = 100,
    num_points: int = 50,
    gas_type: str = "H2"
) -> dict:
    """
    生成压力-质量曲线数据
    
    Args:
        volume_liters: 容器体积 (升)
        temperature_celsius: 温度 (摄氏度)
        pressure_min: 最小压力 (MPa)
        pressure_max: 最大压力 (MPa)
        num_points: 数据点数量
        gas_type: 气体类型 ("H2", "CH4", "O2")
    
    Returns:
        包含压力、理想气体质量、真实气体质量和压缩因子的字典
    """
    pressures = np.linspace(pressure_min, pressure_max, num_points)
    
    masses_ideal = []
    masses_real = []
    compressibility_factors = []
    
    for p in pressures:
        masses_ideal.append(ideal_gas_mass(volume_liters, p, temperature_celsius, gas_type))
        m, z, _ = real_gas_mass(volume_liters, p, temperature_celsius, gas_type)
        masses_real.append(m)
        compressibility_factors.append(z)
    
    return {
        'pressures_mpa': pressures.tolist(),
        'masses_ideal_kg': masses_ideal,
        'masses_real_kg': masses_real,
        'compressibility_factors': compressibility_factors
    }


def generate_temperature_curve(
    volume_liters: float,
    pressure_mpa: float,
    temp_min: float = -40,
    temp_max: float = 100,
    num_points: int = 50,
    gas_type: str = "H2"
) -> dict:
    """
    生成温度-质量曲线数据
    
    Args:
        volume_liters: 容器体积 (升)
        pressure_mpa: 压力 (MPa)
        temp_min: 最小温度 (°C)
        temp_max: 最大温度 (°C)
        num_points: 数据点数量
        gas_type: 气体类型 ("H2", "CH4", "O2")
    
    Returns:
        包含温度、理想气体质量、真实气体质量和压缩因子的字典
    """
    temperatures = np.linspace(temp_min, temp_max, num_points)
    
    masses_ideal = []
    masses_real = []
    compressibility_factors = []
    
    for t in temperatures:
        masses_ideal.append(ideal_gas_mass(volume_liters, pressure_mpa, t, gas_type))
        m, z, _ = real_gas_mass(volume_liters, pressure_mpa, t, gas_type)
        masses_real.append(m)
        compressibility_factors.append(z)
    
    return {
        'temperatures_celsius': temperatures.tolist(),
        'masses_ideal_kg': masses_ideal,
        'masses_real_kg': masses_real,
        'compressibility_factors': compressibility_factors
    }


# ============== 常用储气容器参数 ==============
STANDARD_CONTAINERS = {
    "小型气瓶 (40L@20MPa)": {"volume_liters": 40, "max_pressure_mpa": 20},
    "中型气瓶 (50L@20MPa)": {"volume_liters": 50, "max_pressure_mpa": 20},
    "高压气瓶 (50L@35MPa)": {"volume_liters": 50, "max_pressure_mpa": 35},
    "超高压气瓶 (50L@70MPa)": {"volume_liters": 50, "max_pressure_mpa": 70},
    "III型瓶 (150L@35MPa)": {"volume_liters": 150, "max_pressure_mpa": 35},
    "IV型瓶 (150L@70MPa)": {"volume_liters": 150, "max_pressure_mpa": 70},
    "小型储罐 (100L@20MPa)": {"volume_liters": 100, "max_pressure_mpa": 20},
    "中型储罐 (500L@20MPa)": {"volume_liters": 500, "max_pressure_mpa": 20},
    "大型储罐 (1000L@10MPa)": {"volume_liters": 1000, "max_pressure_mpa": 10},
    "自定义": {"volume_liters": None, "max_pressure_mpa": None}
}


if __name__ == "__main__":
    # 测试用例
    print("=" * 70)
    print("Gas Mass Calculation Test")
    print(f"CoolProp Available: {COOLPROP_AVAILABLE}")
    print("=" * 70)
    
    # 测试参数：50L 气瓶，25°C
    volume = 50
    temperature = 25
    
    # NIST 参考值 (25°C, 不同压力)
    nist_ref = {
        "H2": {20: 0.7241, 35: 1.1658, 70: 1.9611, 100: 2.4711},
        "CH4": {20: 7.2675},
        "O2": {20: 13.278}
    }
    
    print(f"\n{'Gas':^6} | {'P(MPa)':^7} | {'Ideal(kg)':^10} | {'Real(kg)':^10} | {'NIST(kg)':^10} | {'Dev%':^8} | {'Z':^6} | {'Method':^20}")
    print("-" * 95)
    
    for gas_type in SUPPORTED_GASES:
        for pressure in [20, 35, 70, 100]:
            if pressure not in nist_ref.get(gas_type, {}):
                continue
            
            result = calculate_mass_range(volume, pressure, temperature, gas_type)
            nist = nist_ref[gas_type][pressure]
            dev_nist = (result['mass_real_kg'] - nist) / nist * 100
            
            print(f"{gas_type:^6} | {pressure:^7} | {result['mass_ideal_kg']:^10.4f} | {result['mass_real_kg']:^10.4f} | {nist:^10.4f} | {dev_nist:^+8.2f} | {result['compressibility_factor']:^6.4f} | {result['method']:^20}")
    
    print("=" * 70)
