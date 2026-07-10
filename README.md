# Smilei Typing

[English](README.en.md) | **简体中文**

为 [**Smilei**](https://smileipic.github.io/Smilei/) PIC 模拟器 namelist 提供 **VS Code Pylance 代码提示**、**参数自动补全** 与 **运行时合法性检查** 的 Python 包。

## 特性

- **完整的类型注解**：所有 Smilei namelist 块（`Main`, `Species`, `Laser`, `DiagFields` 等）均带有详细的 `Literal` 类型限制与文档。
- **VS Code / Pylance 支持**：安装后直接在编辑器中获得参数名、类型、合法取值范围的悬停提示与自动补全。
- **运行时验证**：构造 namelist 块时会自动检查参数类型、枚举值范围、数值约束等。
- **跨参数校验**：例如 `cluster_width` 自动检查是否整除 X 方向每个 patch 的单元格数；`number_of_patches` 自动检查是否为 2 的幂。
- **CFL 条件检查**：`Main` 根据 `cell_length` 与 `timestep` 检查显式电磁场 CFL 条件，超出稳定限制立即报错。
- **Patch 网格尺寸报告**：输出每个 patch 在各方向覆盖的 cell 数与长度，便于判断 `number_of_patches` 是否合理。
- **2D 靶材几何可视化**：基于 `Species.number_density` 采样并导出 2D 笛卡尔靶材密度图，支持归一化或物理单位（μm / mm / nm / m）。
- **中英文切换**：默认英文，调用 `set_language("zh")` 可切换为中文提示与错误信息。

## 更新日志

### v0.3.0

- **新增 Smilei Inspector 桌面版**：提供类 VS Code 的深色 GUI，普通用户推荐直接下载 Release 中的 Windows exe / macOS dmg 二进制安装文件使用。
- **新增完整代码工作区体验**：支持打开文件/文件夹、拖放 namelist、保存、运行检查、树状已识别块、点击 block 跳转代码、行号与 minimap 快速浏览。
- **新增独立 2D 可视化界面**：工具栏可在代码区和靶材可视化设置间切换，支持物种勾选、叠加/分别绘制、图名、DPI、坐标范围、PNG 保存、鼠标拖动平移和滚轮缩放。
- **新增桌面设置能力**：支持中英文界面切换、字体与字号设置，并在设置中说明 `Ctrl`/`Command` + `Shift` + `+` / `-` 字体缩放快捷键。
- **内置科学计算依赖并支持扩展包**：二进制版预置 NumPy、SciPy、Matplotlib，并可从 PyPI 或本地 wheel/zip 临时导入额外 Python 包。
- **完善 namelist 检查覆盖**：补充 TimeSelection 列表形式、源代码位置记录、物理单位自动推导/回退，以及 PyInstaller 优化构建。

### v0.2.0

- **新增 CFL 条件检查**：`Main` 构造时自动校验 `timestep` 是否超过 Cartesian CFL 极限。
- **新增 Patch 网格摘要**：`get_patch_grid_summary()` / `print_main_diagnostics()` 可输出每个方向的 cells/patch、patch 长度与总数。
- **新增 2D 靶材可视化**：`inspect_namelist()` 与 `visualize_species_density_images_2d()` 支持读取 namelist 并生成各物种密度图。
- **新增坐标单位切换**：可视化接口新增 `length_unit` 参数，可在归一化单位与物理单位（μm、mm、nm、m）之间切换。
- **新增运行时注册表**：`registry.py` 自动记录已创建的 block 与验证错误，辅助工具无需手动传递对象即可获取 `Main` 或 `Species`。
- **新增兼容别名包**：`smilei_namelist` 作为 `smilei_typing` 的向后兼容别名保留。
- **新增几何测试用例**：`geometry_tests/` 包含平面靶、锥形靶、多层靶等最小示例。

## 安装

如果只是使用桌面检查器，推荐优先从 GitHub Release 下载已经打包好的 Windows `.exe`
或 macOS `.dmg`。只有需要二次开发或从源码调试时，才建议使用下面的 Python 安装方式。

```bash
python -m pip install -e .
```

如需桌面检查器：

```bash
python -m pip install -e ".[app]"
smilei-inspector
```

## 桌面检查器（开发版）

桌面界面采用类似 VS Code 的深色编辑布局，当前提供：

- 通过“文件 → 打开”导入 `.py` namelist，或直接拖放文件；
- 通过“文件 → 打开文件夹”浏览目录中的 Python 输入文件；
- 工作区采用目录树显示文件，并按 block 类型组织检查结果；单击已识别 block 可跳转到实际执行的构造函数行；
- 在带行号与缩略图 minimap 的内置编辑器修改并保存脚本，按 `F5` 或点击“运行检查”；
- 显示 CFL、patch 网格、验证错误、已识别 block 和物种；
- 点击工具栏“可视化”在代码区与靶材可视化界面之间切换；
- 对 `2Dcartesian` 的 `Species.number_density` 做二维可视化，支持勾选物种、叠加/分别绘制、图名、DPI、X/Y 范围和 PNG 保存位置；
- 可视化预览支持鼠标拖动平移、滚轮缩放、双击或按钮重置显示区域；
- 在归一化、μm、nm、mm、m 坐标单位之间切换。
- 内置 NumPy、SciPy 与 Matplotlib；
- 通过“Python 包”菜单从 PyPI 安装，或导入本地 wheel/zip。外部包会保存到用户数据目录，升级 exe 后仍可继续使用。
- 通过“视图”菜单重新打开已关闭的工作区、检查结果面板或主工具栏；
- 通过 `Ctrl`/`Command` + `Shift` + `+` / `-` 调整代码字体大小，也可在“设置 → 外观”中选择字体与字号并查看快捷键说明；
- 通过“设置 → 语言”即时切换中文/英文，验证错误与 Main 诊断输出也会随之切换。

如果选择物理坐标而 `Main.reference_angular_frequency_SI` 未设置，检查器会尝试根据
`wavelength_SI`、`laser_wavelength_SI`、`lambda0_SI` 或 `lambda_SI` 自动推导；无法推导时
会给出提示并退回归一化坐标，不会让已经通过的 namelist 检查变成失败。

外部二进制包必须提供与应用内 Python 3.12 和当前操作系统/CPU 匹配的 wheel。例如 Windows
版本通常需要 `cp312-win_amd64.whl`。从不可信来源安装 Python 包可能执行任意代码。

注意：检查会执行 namelist 中的 Python 代码，因此只应打开你信任的输入文件。

### 构建 Windows 可执行文件

在 PowerShell 中运行：

```powershell
.\scripts\build_windows.ps1
```

脚本使用 Python 3.12 创建本地 `.venv-win`，运行测试，并通过 PyInstaller 生成
`dist\SmileiInspector.exe`。Python、Qt、NumPy 与 Matplotlib 都会打包进 exe，目标电脑无需另装依赖。
构建过程使用 `scripts/smilei_inspector_optimized.spec`，保留 NumPy / SciPy / Matplotlib / pip / setuptools，
但过滤测试、示例和构建辅助模块，以降低 exe 体积和运行时解包压力。

调试已安装环境时可跳过重复安装：

```powershell
.\scripts\build_windows.ps1 -SkipInstall
```

### 构建 macOS 应用

macOS 版本必须在 macOS 机器上构建：

```bash
./scripts/build_macos.sh
```

输出为 `dist/SmileiInspector.app`，同样包含运行依赖。Windows 不能直接生成可发布的 macOS `.app`。

推荐导入名：

```python
import smilei_typing as sn
```

旧的 `smilei_namelist` 仅作为兼容别名保留，新代码建议统一使用 `smilei_typing`。

如果未通过 pip 安装，也可在脚本顶部临时加入路径：

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from smilei_typing import *
```

## 快速开始

```python
from smilei_typing import (
    Main, Species, LaserGaussian2D, DiagFields,
    DiagParticleBinning, Checkpoints, set_language
)

set_language("zh")  # 可选：切换到中文提示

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
    boundary_conditions=[["reflective", "reflective"], ["periodic", "periodic"]],
)

LaserGaussian2D(
    box_side="xmin",
    a0=1.0,
    omega=1.0,
    focus=[5.0, 10.0],
    waist=3.0,
)

DiagFields(every=10, fields=["Ex", "Ey", "Bz"])

DiagParticleBinning(
    deposited_quantity="weight",
    every=5,
    species=["electrons"],
    axes=[["x", 0.0, 10.0, 100]],
)

Checkpoints(dump_step=1000, keep_n_dumps=2)
```

## 运行时验证

错误的参数取值会立即抛出 `ValidationError`：

```python
from smilei_typing import Main

# 错误的 geometry 取值
Main(geometry="4Dcartesian")
# ValidationError: [Main.geometry] Value '4Dcartesian' is not allowed...

# cluster_width 不整除 patch 单元格数
Main(
    geometry="1Dcartesian",
    grid_length=[16.0],
    cell_length=[0.01],
    number_of_patches=[64],
    cluster_width=3,  # 25 cells/patch，3 不能整除 25
)
# ValidationError: cluster_width (3) must divide ...
```

### CFL 条件检查

```python
Main(
    geometry="2Dcartesian",
    grid_length=[10., 20.],
    cell_length=[0.1, 0.1],
    number_of_patches=[4, 8],
    timestep=0.08,  # 2D CFL 约为 0.07071，会报错
)
```

### Patch 网格尺寸输出

```python
from smilei_typing import Main, print_main_diagnostics, get_patch_grid_summary

main = Main(
    geometry="2Dcartesian",
    grid_length=[10., 20.],
    cell_length=[0.1, 0.1],
    number_of_patches=[4, 8],
    timestep=0.05,
)

print_main_diagnostics(main)
summary = get_patch_grid_summary(main)
print(summary["cells_per_patch"])      # [25, 25]
print(summary["patch_grid_length"])    # [2.5, 2.5]
```

如果 namelist 中没有把 `Main(...)` 赋给变量，也可以在加载后调用 `print_main_diagnostics()`，包会自动使用最近创建的 `Main` 块。

## 2D 靶材几何可视化

可视化器支持 `Main.geometry="2Dcartesian"`。推荐使用 `inspect_namelist()`：

```python
from smilei_typing import inspect_namelist

inspect_namelist("input.py")
```

运行后会自动打印 CFL / patch 诊断报告。如果需要同时生成密度图，通过 `viz` 参数控制：

```python
# 不做图，仅打印诊断
inspect_namelist("input.py", viz=False)

# 做图，使用默认参数
inspect_namelist("input.py", viz=True)

# 做图，用元组精细控制（species, nx, ny, output, length_unit, full_box）
# 不需要改的位置传 None 即可保持默认值
inspect_namelist(
    "input.py",
    viz=(["Au_target", "Hydrogen"], None, None, "smilei_geometry_2d.png", "um", False),
)
```

`viz` 元组按位置的完整说明：

| 位置 | 含义 | 默认 |
|---|---|---|
| 0 | `species` — 物种名称列表，或 `None` 表示全部 | `None` |
| 1 | `nx` — x 方向采样点数 | `1000` |
| 2 | `ny` — y 方向采样点数 | `420` |
| 3 | `output` — 输出文件名 | `"smilei_geometry_2d.png"` |
| 4 | `length_unit` — `"normalized"` / `"um"` / `"mm"` / `"nm"` / `"m"` | `"normalized"` |
| 5 | `full_box` — 是否强制绘制完整模拟盒 | `False` |

当选择多个物种时，输出文件自动追加物种名，例如 `smilei_geometry_2d_Au_target.png`。需要运行环境安装 `numpy`；安装 `matplotlib` 可获得坐标轴与色条；没有 `matplotlib` 时自动退化为基础 PNG 热图，并额外写出同名 `.txt` 元数据文件。

使用物理单位时，namelist 中必须设置 `Main.reference_angular_frequency_SI`，否则会因为无法做归一化→SI 换算而报错。换算关系：

```
物理长度 (m) = 归一化长度 × c / reference_angular_frequency_SI
```

### 推荐做法：保持输入文件干净

**建议在项目根目录新建一个独立的检查脚本**（如 `inspect_namelist.py`），专门用来调用 `sn.inspect_namelist()`，而不要在你的 Smilei 输入文件（`input.py`）里写 `import smilei_typing`。这样可以让输入文件保持干净，避免把类型检查或可视化代码带入实际模拟环境：

```python
# check_input.py  —— 独立的检查脚本，不污染 input.py
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import smilei_typing as sn

# 只检查，不画图
sn.inspect_namelist("input.py", viz=False)

# 或者检查 + 出图
sn.inspect_namelist(
    "input.py",
    viz=(["Au_target", "Hydrogen"], None, None, "geo.png", "um", False),
)
```

项目根目录已经提供了一个示例 `inspect_namelist.py`，可以直接运行：

```bash
python inspect_namelist.py
```

`inspect_namelist()` 会在执行输入文件前自动注入 `Main`, `Species`, `LaserGaussian2D` 等构造器，因此被检查的文件不需要额外写 `from smilei_typing import *`。

### 几何测试脚本

`geometry_tests/` 目录包含几个最小 namelist：

- `geometry_test_flat.py`：平面靶，Au + H。
- `geometry_test_cone.py`：锥形靶，Au + H。
- `geometry_test_layers.py`：多层靶，Au + C + H + 预等离子体电子。
- `test.py`：运行时验证测试，包含故意触发的错误样例。

## 语言切换

```python
from smilei_typing import set_language, get_language

set_language("zh")   # 中文
set_language("en")   # 英文（默认）
```

切换语言后，所有新抛出的验证错误信息以及文档字符串均会以对应语言呈现。

## 项目结构

```
smilei_typing/
├── __init__.py       # 包入口，导出所有块与工具函数
├── blocks.py         # 所有 Smilei namelist 块的实现（类型注解 + 运行时验证）
├── blocks.pyi        # 存根文件，供 Pylance 静态分析
├── validators.py     # 验证器装饰器与规则库
├── diagnostics.py    # CFL / patch 报告与 2D number_density 可视化
├── registry.py       # 运行时块注册表
├── i18n.py           # 国际化（中英文）
└── profiles.py       # 预定义剖面类型提示
pyproject.toml        # 包安装配置
inspect_namelist.py   # 极简 CLI 检查脚本
```

## 支持的 Namelist 块

- **核心**：`Main`, `LoadBalancing`, `MultipleDecomposition`, `Vectorization`, `MovingWindow`
- **滤波**：`CurrentFilter`, `FieldFilter`
- **粒子**：`Species`, `ParticleInjector`
- **碰撞/辐射**：`Collisions`, `RadiationReaction`, `MultiphotonBreitWheeler`
- **激光**：`Laser`, `LaserPlanar1D`, `LaserGaussian2D/3D/AM`, `LaserSmoothing2D/3D`, `LaserOffset`
- **包络**：`LaserEnvelope`, `LaserEnvelopePlanar1D`, `LaserEnvelopeGaussian2D/3D/AM`
- **场/天线**：`ExternalField`, `PrescribedField`, `Antenna`
- **边界**：`PartWall`
- **诊断**：`DiagScalar`, `DiagFields`, `DiagProbe`, `DiagParticleBinning`, `DiagScreen`, `DiagRadiationSpectrum`, `DiagTrackParticles`, `DiagNewParticles`, `DiagPerformances`
- **检查点**：`Checkpoints`

## 支持的预定义剖面

**空间剖面**：`constant`, `trapezoidal`, `gaussian`, `polygonal`, `cosine`, `polynomial`

**时间剖面**：`tconstant`, `ttrapezoidal`, `tgaussian`, `tpolygonal`, `tcosine`, `tpolynomial`, `tsin2plateau`

## 依赖

- Python >= 3.9
- 无第三方运行时依赖
- 可选：`numpy`（2D 可视化需要）；`matplotlib`（获得更完整的图形标注）

## 许可证

MIT
