<div align="right">
  <a href="README.en.md">🇺🇸 English</a>
</div>

# Smilei Namelist Typing

为 [**Smilei**](https://smileipic.github.io/Smilei/) PIC 模拟器提供 **类型注解**、**IDE 自动补全** 与 **运行时参数校验** 的 Python 包。

## 功能

| 特性 | 说明 |
|------|------|
| **IDE 智能提示** | 基于 `Literal` 类型与 `.pyi` 存根，在 VS Code / Pylance 中提供参数名、类型、取值范围的悬停提示与自动补全 |
| **运行时校验** | 构造 namelist 时自动检查参数类型、枚举值、数值约束（如 `number_of_patches` 是否为 2 的幂） |
| **跨参数验证** | 自动校验关联参数合法性，例如 `cluster_width` 是否整除 X 方向每 patch 的单元格数 |
| **双语支持** | 默认英文，调用 `set_language("zh")` 可切换为中文错误提示与文档 |

## 快速开始

### 安装

```bash
pip install -e .
```

### 示例

```python
from smilei_typing import Main, Species, LaserGaussian2D, DiagFields, set_language

set_language("zh")  # 可选：切换中文提示

Main(
    geometry="2Dcartesian",
    grid_length=[10., 20.],
    cell_length=[0.01, 0.01],
    simulation_time=15.,
    timestep=0.005,
    number_of_patches=[64, 64],
)

Species(
    name="electrons",
    position_initialization="random",
    particles_per_cell=100,
    mass=1.0,
    charge=-1.0,
    number_density=10.0,
)

LaserGaussian2D(
    box_side="xmin",
    a0=1.0,
    omega=1.0,
    focus=[5.0, 10.0],
    waist=3.0,
)

DiagFields(
    every=10,
    fields=["Ex", "Ey", "Bz"],
)
```

### 运行时校验示例

```python
from smilei_typing import Main

# 非法 geometry 值会立即报错
Main(geometry="4Dcartesian")
# ValidationError: [Main.geometry] Value '4Dcartesian' is not allowed...
```

## 在其他项目/脚本中使用

如果未通过 `pip install` 安装，可在脚本顶部临时加入包路径：

```python
import sys
sys.path.insert(0, r"D:\smilei\SmileiTyping")  # 指向 smilei_typing 的父目录

from smilei_typing import Main, Species, set_language
```

或使用 `pathlib` 相对定位：

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "SmileiTyping"))

from smilei_typing import *
```

## 支持的模块

- **核心**：`Main`, `LoadBalancing`, `MovingWindow`, `Vectorization` ...
- **粒子**：`Species`, `ParticleInjector`, `Collisions`, `RadiationReaction` ...
- **激光**：`Laser`, `LaserGaussian2D/3D/AM`, `LaserEnvelopeGaussian2D/3D/AM`, `LaserSmoothing2D/3D` ...
- **场与天线**：`ExternalField`, `PrescribedField`, `Antenna`
- **诊断**：`DiagScalar`, `DiagFields`, `DiagParticleBinning`, `DiagProbe`, `DiagScreen`, `DiagTrackParticles` ...
- **检查点**：`Checkpoints`
- **预定义剖面**：`constant`, `trapezoidal`, `gaussian`, `tconstant`, `ttrapezoidal`, `tgaussian`, `tsin2plateau` 等

## 依赖

- Python ≥ 3.9
- 无第三方运行时依赖

## 许可证

MIT
