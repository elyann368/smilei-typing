<div align="right">
  <a href="README.md">🇨🇳 简体中文</a>
</div>

# Smilei Typing

A Python package providing **type hints**, **IDE auto-completion**, and **runtime parameter validation** for [**Smilei**](https://smileipic.github.io/Smilei/) PIC simulation namelists.

## Features

- **Full type annotations**: All Smilei namelist blocks (`Main`, `Species`, `Laser`, `DiagFields`, etc.) carry detailed `Literal` type constraints and docstrings.
- **VS Code / Pylance support**: Get hover hints, parameter names, types, and valid ranges directly in the editor.
- **Runtime validation**: Automatic type checking, enum validation, and numeric constraints when constructing namelist blocks.
- **Cross-parameter validation**: e.g. `cluster_width` must divide the X cells-per-patch count; `number_of_patches` must be powers of 2.
- **CFL condition check**: `Main` automatically checks whether `timestep` exceeds the explicit EM CFL limit from `cell_length`.
- **Patch grid summary**: Reports cells per patch, patch length, and total patch count per axis.
- **2D target geometry visualization**: Sample `Species.number_density` and export 2D Cartesian density maps, with optional physical-unit axes (μm / mm / nm / m).
- **Bilingual support**: Default English; call `set_language("zh")` to switch validation messages and docstrings to Chinese.

## Changelog

### v0.3.0

- **Added the Smilei Inspector desktop app**: a VS Code-like dark GUI. For most users, downloading the Windows exe or macOS dmg binary from GitHub Releases is recommended.
- **Added a fuller code workspace**: open files/folders, drag in namelists, save, run checks, browse recognized blocks as a tree, jump from blocks to code, and use line numbers plus a minimap.
- **Added a dedicated 2D visualization page**: switch between code and target visualization from the toolbar, select species, overlay or split plots, configure title/DPI/axis ranges/PNG output, drag to pan, and scroll to zoom.
- **Added desktop preferences**: Chinese/English UI switching, editor font family/size settings, and shortcut hints for `Ctrl`/`Command` + `Shift` + `+` / `-`.
- **Bundled scientific dependencies and package extension support**: binaries include NumPy, SciPy, and Matplotlib, and can add extra Python packages from PyPI or local wheel/zip files.
- **Expanded namelist checking**: added TimeSelection list support, source-location tracking, physical-unit auto-detection/fallback, and optimized PyInstaller builds.

### v0.2.0

- **Added CFL check**: `Main` now validates `timestep` against the Cartesian CFL limit at construction time.
- **Added patch grid summary**: `get_patch_grid_summary()` and `print_main_diagnostics()` report per-axis cells/patch, patch length, and totals.
- **Added 2D target visualization**: `inspect_namelist()` and `visualize_species_density_images_2d()` can read a namelist and generate per-species density images.
- **Added coordinate unit switching**: Visualization functions gain a `length_unit` parameter to toggle between normalized units and physical units (μm, mm, nm, m).
- **Added runtime registry**: `registry.py` automatically tracks created blocks and validation errors, so helper tools can discover `Main` or `Species` without manual passing.
- **Added compatibility alias package**: `smilei_namelist` re-exports `smilei_typing` for backward compatibility.
- **Added geometry test cases**: `geometry_tests/` contains minimal flat-target, cone-target, and multi-layer examples.

## Installation

If you only want the desktop inspector, prefer downloading the prebuilt Windows `.exe`
or macOS `.dmg` from GitHub Releases. Use the Python installation below mainly for development
or source-level debugging.

```bash
python -m pip install -e .
```

Recommended import:

```python
import smilei_typing as sn
```

The old `smilei_namelist` name is kept as a compatibility alias; new code should use `smilei_typing`.

If you have not installed via pip, temporarily add the package path at the top of your script:

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from smilei_typing import *
```

## Quick Start

```python
from smilei_typing import (
    Main, Species, LaserGaussian2D, DiagFields,
    DiagParticleBinning, Checkpoints, set_language
)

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

## Runtime Validation

Invalid parameter values raise `ValidationError` immediately:

```python
from smilei_typing import Main

# Invalid geometry value
Main(geometry="4Dcartesian")
# ValidationError: [Main.geometry] Value '4Dcartesian' is not allowed...

# cluster_width does not divide cells per patch in X
Main(
    geometry="1Dcartesian",
    grid_length=[16.0],
    cell_length=[0.01],
    number_of_patches=[64],
    cluster_width=3,  # 25 cells/patch, 3 does not divide 25
)
# ValidationError: cluster_width (3) must divide ...
```

### CFL Condition Check

```python
Main(
    geometry="2Dcartesian",
    grid_length=[10., 20.],
    cell_length=[0.1, 0.1],
    number_of_patches=[4, 8],
    timestep=0.08,  # 2D CFL limit ~0.07071, will raise
)
```

### Patch Grid Summary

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

If the namelist does not assign `Main(...)` to a variable, you can still call `print_main_diagnostics()` after loading; the package automatically uses the most recently created `Main` block.

## 2D Target Geometry Visualization

The visualizer supports `Main.geometry="2Dcartesian"`. The recommended entry point is `inspect_namelist()`:

```python
from smilei_typing import inspect_namelist

inspect_namelist("input.py")
```

This prints the CFL / patch diagnostics. To also generate density images, control it via the `viz` parameter:

```python
# Only check, skip plotting
inspect_namelist("input.py", viz=False)

# Plot with default settings
inspect_namelist("input.py", viz=True)

# Fine-grained control via a tuple: (species, nx, ny, output, length_unit, full_box)
# Pass None at any position to keep the default for that slot.
inspect_namelist(
    "input.py",
    viz=(["Au_target", "Hydrogen"], None, None, "smilei_geometry_2d.png", "um", False),
)
```

`viz` tuple position reference:

| Position | Meaning | Default |
|---|---|---|
| 0 | `species` — list of species names, or `None` for all | `None` |
| 1 | `nx` — x-direction sample count | `1000` |
| 2 | `ny` — y-direction sample count | `420` |
| 3 | `output` — output filename | `"smilei_geometry_2d.png"` |
| 4 | `length_unit` — `"normalized"` / `"um"` / `"mm"` / `"nm"` / `"m"` | `"normalized"` |
| 5 | `full_box` — force full simulation box | `False` |

When multiple species are selected, output filenames are auto-suffixed, e.g. `smilei_geometry_2d_Au_target.png`. Requires `numpy` in the runtime environment; install `matplotlib` for labeled axes and colorbars. Without `matplotlib`, a basic PNG heatmap is written together with a `.txt` metadata file.

Physical-unit conversion requires `Main.reference_angular_frequency_SI` to be set; otherwise a clear error is raised. The conversion formula is:

```
physical_length (m) = normalized_length × c / reference_angular_frequency_SI
```

### Recommended practice: keep input files clean

**Create a separate check script** (e.g. `check_input.py`) that calls `sn.inspect_namelist()`, rather than adding `import smilei_typing` inside your actual Smilei input file (`input.py`). This keeps the input file clean and avoids bringing type-checking or visualization code into the simulation runtime:

```python
# check_input.py — standalone check script, does not pollute input.py
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import smilei_typing as sn

# Check only, no plot
sn.inspect_namelist("input.py", viz=False)

# Or check + generate images
sn.inspect_namelist(
    "input.py",
    viz=(["Au_target", "Hydrogen"], None, None, "geo.png", "um", False),
)
```

The project root already provides an example `inspect_namelist.py` that you can run directly:

```bash
python inspect_namelist.py
```

`inspect_namelist()` injects `Main`, `Species`, `LaserGaussian2D`, etc. into the execution namespace, so the inspected file does not need `from smilei_typing import *`.

### Geometry Test Scripts

The `geometry_tests/` directory contains minimal namelists:

- `geometry_test_flat.py`: flat target, Au + H.
- `geometry_test_cone.py`: cone / frustum target, Au + H.
- `geometry_test_layers.py`: multi-layer target, Au + C + H + pre-plasma electrons.
- `test.py`: runtime validation tests with intentionally triggered errors.

## Language Switching

```python
from smilei_typing import set_language, get_language

set_language("zh")   # Chinese
set_language("en")   # English (default)
```

After switching, all newly raised validation errors and docstrings are presented in the chosen language.

## Project Structure

```
smilei_typing/
├── __init__.py       # Package entry: exports all blocks and helpers
├── blocks.py         # Smilei namelist block implementations (types + validation)
├── blocks.pyi        # Stub file for Pylance static analysis
├── validators.py     # Validation decorators and rule library
├── diagnostics.py    # CFL / patch reports and 2D number_density visualization
├── registry.py       # Runtime block registry
├── i18n.py           # Internationalization (EN / ZH)
└── profiles.py       # Predefined profile type hints
pyproject.toml        # Package installation config
inspect_namelist.py   # Minimal CLI check script
```

## Supported Namelist Blocks

- **Core**: `Main`, `LoadBalancing`, `MultipleDecomposition`, `Vectorization`, `MovingWindow`
- **Filters**: `CurrentFilter`, `FieldFilter`
- **Particles**: `Species`, `ParticleInjector`
- **Collisions / Radiation**: `Collisions`, `RadiationReaction`, `MultiphotonBreitWheeler`
- **Lasers**: `Laser`, `LaserPlanar1D`, `LaserGaussian2D/3D/AM`, `LaserSmoothing2D/3D`, `LaserOffset`
- **Envelopes**: `LaserEnvelope`, `LaserEnvelopePlanar1D`, `LaserEnvelopeGaussian2D/3D/AM`
- **Fields / Antennas**: `ExternalField`, `PrescribedField`, `Antenna`
- **Walls**: `PartWall`
- **Diagnostics**: `DiagScalar`, `DiagFields`, `DiagProbe`, `DiagParticleBinning`, `DiagScreen`, `DiagRadiationSpectrum`, `DiagTrackParticles`, `DiagNewParticles`, `DiagPerformances`
- **Checkpoints**: `Checkpoints`

## Supported Predefined Profiles

**Spatial**: `constant`, `trapezoidal`, `gaussian`, `polygonal`, `cosine`, `polynomial`

**Temporal**: `tconstant`, `ttrapezoidal`, `tgaussian`, `tpolygonal`, `tcosine`, `tpolynomial`, `tsin2plateau`

## Dependencies

- Python >= 3.9
- No third-party runtime dependencies
- Optional: `numpy` (required for 2D visualization); `matplotlib` (for richer plot labels)

## License

MIT
