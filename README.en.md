<div align="right">
  <a href="README.md">🇨🇳 简体中文</a>
</div>

# Smilei Namelist Typing

A Python package that provides **type hints**, **IDE auto-completion**, and **runtime parameter validation** for [**Smilei**](https://smileipic.github.io/Smilei/) PIC simulation namelists.

## Features

| Feature | Description |
|---------|-------------|
| **IDE IntelliSense** | Hover hints and auto-completion for parameter names, types, and valid ranges in VS Code / Pylance via `Literal` types and `.pyi` stubs |
| **Runtime Validation** | Automatic type checking, enum validation, and numeric constraints when constructing namelist blocks (e.g. `number_of_patches` must be powers of 2) |
| **Cross-parameter Validation** | Checks related-parameter legality, e.g. `cluster_width` must divide the number of cells per patch in X |
| **Bilingual Support** | Default English; call `set_language("zh")` to switch validation messages and docstrings to Chinese |

## Quick Start

### Installation

```bash
pip install -e .
```

### Example

```python
from smilei_typing import Main, Species, LaserGaussian2D, DiagFields, set_language

set_language("zh")  # optional: switch to Chinese hints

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

### Runtime Validation Example

```python
from smilei_typing import Main

# Invalid geometry value raises immediately
Main(geometry="4Dcartesian")
# ValidationError: [Main.geometry] Value '4Dcartesian' is not allowed...
```

## Using in Other Projects / Scripts

If you have not installed via `pip install`, temporarily add the package path at the top of your script:

```python
import sys
sys.path.insert(0, r"D:\smilei\SmileiTyping")  # parent directory of smilei_typing

from smilei_typing import Main, Species, set_language
```

Or use `pathlib` for relative positioning:

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "SmileiTyping"))

from smilei_typing import *
```

## Supported Blocks

- **Core**: `Main`, `LoadBalancing`, `MovingWindow`, `Vectorization` ...
- **Particles**: `Species`, `ParticleInjector`, `Collisions`, `RadiationReaction` ...
- **Lasers**: `Laser`, `LaserGaussian2D/3D/AM`, `LaserEnvelopeGaussian2D/3D/AM`, `LaserSmoothing2D/3D` ...
- **Fields & Antennas**: `ExternalField`, `PrescribedField`, `Antenna`
- **Diagnostics**: `DiagScalar`, `DiagFields`, `DiagParticleBinning`, `DiagProbe`, `DiagScreen`, `DiagTrackParticles` ...
- **Checkpoints**: `Checkpoints`
- **Predefined Profiles**: `constant`, `trapezoidal`, `gaussian`, `tconstant`, `ttrapezoidal`, `tgaussian`, `tsin2plateau`, etc.

## Dependencies

- Python ≥ 3.9
- No third-party runtime dependencies

## License

MIT
