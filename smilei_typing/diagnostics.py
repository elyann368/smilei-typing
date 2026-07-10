"""Inspection and visualization helpers for Smilei namelists."""
from __future__ import annotations

import math
import os
import runpy
import struct
import sys
import tempfile
import zlib
from importlib import import_module
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

from .i18n import get_language
from .registry import clear_registry, clear_validation_errors, get_blocks, get_validation_errors, latest_block
from .validators import ValidationError, compute_cfl_limit, compute_number_of_cells


# Speed of light in SI (m/s). Used for normalized -> physical length conversion.
_C_SI: float = 299792458.0

# Allowed length units and their display labels.
_LENGTH_UNIT_ALIASES: Dict[str, str] = {
    "normalized": "normalized",
    "m": "m",
    "meter": "m",
    "metre": "m",
    "mm": "mm",
    "millimeter": "mm",
    "millimetre": "mm",
    "um": "\u03bcm",
    "\u03bcm": "\u03bcm",
    "micrometer": "\u03bcm",
    "micrometre": "\u03bcm",
    "micron": "\u03bcm",
    "nm": "nm",
    "nanometer": "nm",
    "nanometre": "nm",
}


def _get_param(obj: Any, key: str, default: Any = None) -> Any:
    if obj is None:
        return default
    if hasattr(obj, "get"):
        return obj.get(key, default)
    return getattr(obj, key, default)


def _get_length_scale_info(main: Any, length_unit: str) -> Tuple[float, str]:
    """Return (scale_factor, display_label) to convert normalized lengths to the requested unit.

    Smilei normalized lengths are in units of c/omega0, where omega0 is the
    reference angular frequency set in ``Main.reference_angular_frequency_SI``.
    """
    unit_key = length_unit.strip().lower()
    if unit_key not in _LENGTH_UNIT_ALIASES:
        allowed = ", ".join(sorted(set(_LENGTH_UNIT_ALIASES.values())))
        raise ValidationError(
            f"Unsupported length_unit {length_unit!r}. Must be one of: {allowed}",
            f"不支持的长度单位 {length_unit!r}。必须是以下之一: {allowed}",
        )
    label = _LENGTH_UNIT_ALIASES[unit_key]
    if label == "normalized":
        return 1.0, label

    omega = _get_param(main, "reference_angular_frequency_SI")
    if omega is None or float(omega) <= 0.0:
        raise ValidationError(
            "Cannot convert to physical units: Main.reference_angular_frequency_SI must be a positive SI angular frequency",
            "无法转换到物理单位: Main.reference_angular_frequency_SI 必须是正数的 SI 角频率",
        )
    c_over_omega = _C_SI / float(omega)  # meters per normalized unit
    multipliers = {
        "m": 1.0,
        "mm": 1e3,
        "\u03bcm": 1e6,
        "nm": 1e9,
    }
    return c_over_omega * multipliers[label], label


def _require_main(main: Optional[Any] = None) -> Any:
    main = main or latest_block("Main")
    if main is None:
        raise ValidationError(
            "No Main block is available. Create Main(...) first or pass main=...",
            "没有可用的 Main 块。请先创建 Main(...)，或传入 main=...",
        )
    return main


def get_patch_grid_summary(main: Optional[Any] = None) -> Dict[str, Any]:
    """Return cells and physical grid size handled by each patch."""
    main = _require_main(main)
    patches = _get_param(main, "number_of_patches")
    cell_length = _get_param(main, "cell_length")
    n_cells = compute_number_of_cells(main)

    if patches is None or cell_length is None or n_cells is None:
        raise ValidationError(
            "Main requires number_of_patches plus either number_of_cells or grid_length/cell_length for patch summary",
            "Main 需要 number_of_patches，并提供 number_of_cells 或 grid_length/cell_length，才能输出 patch 摘要",
        )
    if len(n_cells) != len(patches):
        raise ValidationError(
            f"number_of_cells ({len(n_cells)} dims) and number_of_patches ({len(patches)} dims) must have the same length",
            f"number_of_cells ({len(n_cells)} 维) 和 number_of_patches ({len(patches)} 维) 长度必须相同",
        )

    cells_per_patch: List[int] = []
    patch_grid_length: List[float] = []
    for nc, npatch, dx in zip(n_cells, patches, cell_length):
        cells_per_patch.append(int(nc) // int(npatch))
        patch_grid_length.append(cells_per_patch[-1] * float(dx))

    return {
        "geometry": _get_param(main, "geometry"),
        "number_of_cells": n_cells,
        "cell_length": [float(v) for v in cell_length],
        "number_of_patches": list(patches),
        "cells_per_patch": cells_per_patch,
        "patch_grid_length": patch_grid_length,
        "total_patches": int(_product(patches)),
        "cells_per_patch_total": int(_product(cells_per_patch)),
    }


def get_main_diagnostics(main: Optional[Any] = None) -> Dict[str, Any]:
    """Return CFL and patch-size diagnostics for a Main block."""
    main = _require_main(main)
    cell_length = _get_param(main, "cell_length")
    timestep = _get_param(main, "timestep")
    cfl_limit = compute_cfl_limit(cell_length) if cell_length is not None else None
    timestep_over_cfl = None
    if timestep is not None and cfl_limit is not None:
        timestep_over_cfl = float(timestep) / cfl_limit

    report = {
        "geometry": _get_param(main, "geometry"),
        "maxwell_solver": _get_param(main, "maxwell_solver"),
        "cell_length": [float(v) for v in cell_length] if cell_length is not None else None,
        "timestep": float(timestep) if timestep is not None else None,
        "cfl_limit": cfl_limit,
        "timestep_over_cfl": timestep_over_cfl,
        "is_cfl_ok": None if timestep_over_cfl is None else timestep_over_cfl <= 1.0,
        "patches": None,
    }

    try:
        report["patches"] = get_patch_grid_summary(main)
    except ValidationError:
        report["patches"] = None
    return report


def format_main_diagnostics(main: Optional[Any] = None) -> str:
    """Format CFL and patch-size diagnostics as a concise text report."""
    report = get_main_diagnostics(main)
    zh = get_language() == "zh"
    lines = ["Smilei Main 诊断" if zh else "Smilei Main diagnostics"]
    lines.append(f"- 几何：{report['geometry']}" if zh else f"- geometry: {report['geometry']}")
    if report["cfl_limit"] is not None and report["timestep"] is not None:
        status = ("通过" if report["is_cfl_ok"] else "失败") if zh else ("OK" if report["is_cfl_ok"] else "FAIL")
        lines.append(
            "- CFL: "
            + (f"时间步={report['timestep']:.12g}, 极限={report['cfl_limit']:.12g}, " if zh else
               f"timestep={report['timestep']:.12g}, limit={report['cfl_limit']:.12g}, ")
            + f"timestep/CFL={report['timestep_over_cfl']:.6g} [{status}]"
        )
    else:
        lines.append(
            "- CFL：不可用；需要 Main.cell_length 和 Main.timestep"
            if zh
            else "- CFL: unavailable; Main.cell_length and Main.timestep are required"
        )

    patches = report["patches"]
    if patches is None:
        lines.append(
            "- patches：不可用；请配置 number_of_patches 与网格/单元尺寸"
            if zh
            else "- patches: unavailable; configure number_of_patches and grid/cell sizes"
        )
    else:
        axis_names = ("x", "y", "z")
        lines.append(
            ("- patches：" if zh else "- patches: ")
            + f"{patches['number_of_patches']} "
            + (
                f"总数={patches['total_patches']}，每个 patch 单元格总数={patches['cells_per_patch_total']}"
                if zh
                else f"total={patches['total_patches']}, cells/patch total={patches['cells_per_patch_total']}"
            )
        )
        for i, (cells, length) in enumerate(zip(patches["cells_per_patch"], patches["patch_grid_length"])):
            axis = axis_names[i] if i < len(axis_names) else f"dim{i}"
            lines.append(
                f"  - {axis}：每个 patch {cells} 个单元格，patch 长度={length:.12g}"
                if zh
                else f"  - {axis}: {cells} cells/patch, patch length={length:.12g}"
            )
    return "\n".join(lines)


def print_main_diagnostics(main: Optional[Any] = None) -> None:
    """Print CFL and patch-size diagnostics for a Main block."""
    print(format_main_diagnostics(main))


def inspect_namelist(
    input_file: Union[str, Path],
    *,
    viz: Union[bool, Tuple] = True,
    species: Optional[Sequence[str]] = None,
    output: Union[str, Path] = "smilei_geometry_2d.png",
    nx: int = 1000,
    ny: int = 420,
    xlim: Optional[Tuple[float, float]] = None,
    ylim: Optional[Tuple[float, float]] = None,
    full_box: bool = False,
    length_unit: str = "normalized",
    show_validation_errors: bool = True,
) -> Optional[List[Path]]:
    """Load a namelist, print diagnostics, and optionally save one 2D density image per species.

    Parameters
    ----------
    viz :
        Controls visualization. Acceptable forms:

        - ``False`` — skip visualization entirely.
        - ``True``  — use default parameters.
        - ``tuple`` — ``(species, nx, ny, output, length_unit, full_box)``.
          Pass ``None`` at any position to keep the default for that slot.

    The remaining keyword arguments (species, nx, ny, output, xlim, ylim,
    full_box, length_unit) serve as defaults and are overridden by any
    non-``None`` entries in the ``viz`` tuple.

    Physical-unit axes (``length_unit != "normalized"``) require
    ``Main.reference_angular_frequency_SI`` to be set in the namelist.
    """
    input_path = Path(input_file).expanduser().resolve()
    if not input_path.exists():
        raise FileNotFoundError(f"Namelist file does not exist: {input_path}")

    # ------------------------------------------------------------------
    # Resolve visualization control from ``viz``
    # ------------------------------------------------------------------
    make_plot = True
    if isinstance(viz, (tuple, list)):
        make_plot = True
        _species = viz[0] if len(viz) > 0 else None
        _nx = viz[1] if len(viz) > 1 else None
        _ny = viz[2] if len(viz) > 2 else None
        _output = viz[3] if len(viz) > 3 else None
        _length_unit = viz[4] if len(viz) > 4 else None
        _full_box = viz[5] if len(viz) > 5 else None
        if _species is not None:
            species = _species
        if _nx is not None:
            nx = _nx
        if _ny is not None:
            ny = _ny
        if _output is not None:
            output = _output
        if _length_unit is not None:
            length_unit = _length_unit
        if _full_box is not None:
            full_box = _full_box
    elif viz is False:
        make_plot = False

    output_path = Path(output).expanduser()
    if not output_path.is_absolute() and output_path.parent == Path("."):
        output_path = input_path.parent / output_path

    prepare_matplotlib_cache()
    try:
        namespace = load_namelist(input_path)
    except Exception:
        if show_validation_errors:
            print_validation_errors()
        try:
            print_main_diagnostics()
        except ValidationError:
            pass
        raise
    if show_validation_errors:
        print_validation_errors()
    try:
        print_main_diagnostics()
    except ValidationError as exc:
        raise ValidationError(
            f"{input_path}: no Main block was created while loading this namelist. "
            "Check that the file is not empty and that Main(...) is executed at top level.",
            f"{input_path}: 加载这个 namelist 时没有创建 Main 块。"
            "请检查文件不是空文件，并确认 Main(...) 会在顶层执行。",
        ) from exc

    if not make_plot:
        return None

    if not full_box:
        inferred_xlim, inferred_ylim = infer_target_window(namespace)
        xlim = xlim or inferred_xlim
        ylim = ylim or inferred_ylim

    try:
        geometry_pngs = visualize_species_density_images_2d(
            species=species,
            nx=nx,
            ny=ny,
            output=output_path,
            xlim=xlim,
            ylim=ylim,
            length_unit=length_unit,
        )
    except ImportError as exc:
        print(f"Skip geometry visualization: {exc}")
        return None

    for geometry_png in geometry_pngs:
        print(f"Saved 2D target geometry visualization: {geometry_png}")
    return geometry_pngs


def load_namelist(input_file: Union[str, Path]) -> Dict[str, Any]:
    """Execute a namelist file and return its global namespace.

    Smilei block constructors are injected into the execution namespace, so the
    checked namelist may use native Smilei style without importing this package.
    """
    input_path = Path(input_file).expanduser().resolve()
    clear_registry()
    clear_validation_errors()
    input_dir = str(input_path.parent)
    if input_dir not in sys.path:
        sys.path.insert(0, input_dir)
    namespace = runpy.run_path(
        str(input_path),
        init_globals=_inspection_globals(),
        run_name="__smilei_typing_inspect__",
    )
    preprocess = namespace.get("preprocess")
    if callable(preprocess):
        preprocess()
    return namespace


def print_validation_errors() -> None:
    """Print validation errors raised while loading the namelist, including caught ones."""
    errors = get_validation_errors()
    if not errors:
        return
    print("Validation errors raised while loading namelist:")
    for i, error in enumerate(errors, 1):
        print(f"- {i}. {error}")


def _inspection_globals() -> Dict[str, Any]:
    package = import_module("smilei_typing")
    namespace = {name: getattr(package, name) for name in package.__all__ if hasattr(package, name)}
    # Smilei injects these four values before executing a namelist.  Use a
    # deterministic single-process environment for local inspection.
    namespace.update(
        {
            "smilei_mpi_rank": 0,
            "smilei_mpi_size": 1,
            "smilei_omp_threads": 1,
            "smilei_total_cores": 1,
        }
    )
    return namespace


def infer_target_window(namespace: Dict[str, Any]) -> Tuple[Optional[Tuple[float, float]], Optional[Tuple[float, float]]]:
    """Infer a useful 2D target view from common target-design variables."""
    required = ("x_start", "L_scale", "Au_thickness", "H_thickness", "y_center", "Au_L0")
    if not all(name in namespace for name in required):
        return None, None

    x_start = float(namespace["x_start"])
    l_scale = float(namespace["L_scale"])
    au_thickness = float(namespace["Au_thickness"])
    h_thickness = float(namespace["H_thickness"])
    y_center = float(namespace["y_center"])
    au_l0 = float(namespace["Au_L0"])
    pre_length = abs(math.log(0.05 / 50.0)) * l_scale
    au_l1 = _optional_float(namespace, "Au_L1")
    au_theta_rad = _optional_float(namespace, "Au_theta_rad")
    au_thickness1 = _optional_float(namespace, "Au_thickness1")

    if au_l1 is not None and au_theta_rad is not None and abs(au_theta_rad) > 1e-12:
        exit_outer_radius = au_l0 / 2.0 + max(0.0, au_l1 - au_thickness) * math.tan(abs(au_theta_rad))
        if au_thickness1 is not None:
            exit_outer_radius += au_thickness1 / max(math.cos(abs(au_theta_rad)), 1e-12)
        y_margin = max(0.08 * exit_outer_radius, 2.0 * l_scale)
        xlim = (
            x_start - 1.2 * pre_length,
            x_start + au_l1 + 2.0 * l_scale,
        )
        ylim = (
            y_center - exit_outer_radius - y_margin,
            y_center + exit_outer_radius + y_margin,
        )
        return xlim, ylim

    xlim = (
        x_start - 1.2 * pre_length,
        x_start + au_thickness + h_thickness + 2.0 * l_scale,
    )
    ylim = (
        y_center - 0.58 * au_l0,
        y_center + 0.58 * au_l0,
    )
    return xlim, ylim


def _optional_float(namespace: Dict[str, Any], key: str) -> Optional[float]:
    value = namespace.get(key)
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def prepare_matplotlib_cache() -> None:
    """Use a writable temporary matplotlib cache unless the user already set one."""
    if "MPLCONFIGDIR" in os.environ:
        return
    mpl_dir = Path(tempfile.gettempdir()) / "smilei_typing_mplconfig"
    mpl_dir.mkdir(parents=True, exist_ok=True)
    os.environ["MPLCONFIGDIR"] = str(mpl_dir)
    try:
        import matplotlib

        matplotlib.use("Agg", force=True)
    except Exception:
        pass


def visualize_species_density_2d(
    main: Optional[Any] = None,
    *,
    species: Optional[Sequence[Union[str, Any]]] = None,
    nx: int = 800,
    ny: int = 400,
    output: Union[str, Path] = "smilei_geometry_2d.png",
    xlim: Optional[Tuple[float, float]] = None,
    ylim: Optional[Tuple[float, float]] = None,
    log_scale: bool = True,
    threshold_fraction: float = 1e-6,
    show: bool = False,
    dpi: int = 150,
    length_unit: str = "normalized",
    title: Optional[str] = None,
) -> Path:
    """Visualize 2D Cartesian Species.number_density profiles and save a PNG.

    Set ``length_unit`` to ``"um"``, ``"mm"``, ``"nm"`` or ``"m"`` to draw axes in
    physical units instead of Smilei normalized units.
    """
    main = _require_main(main)
    geometry = _get_param(main, "geometry")
    if geometry != "2Dcartesian":
        raise ValidationError(
            f"visualize_species_density_2d only supports 2Dcartesian, got {geometry!r}",
            f"visualize_species_density_2d 目前只支持 2Dcartesian，得到 {geometry!r}",
        )

    try:
        import numpy as np
    except ImportError as exc:
        raise ImportError(
            "visualize_species_density_2d requires numpy. "
            "Install them in the environment used to run the namelist."
        ) from exc

    try:
        import matplotlib.pyplot as plt
        from matplotlib.colors import LogNorm
    except ImportError:
        plt = None
        LogNorm = None

    selected_species = _resolve_species(species)
    if not selected_species:
        raise ValidationError(
            "No Species blocks with number_density are available for visualization",
            "没有可用于可视化的 Species.number_density 设置",
        )

    grid_length = _get_param(main, "grid_length")
    if grid_length is None or len(grid_length) < 2:
        n_cells = compute_number_of_cells(main)
        cell_length = _get_param(main, "cell_length")
        if n_cells is None or cell_length is None or len(n_cells) < 2:
            raise ValidationError(
                "2D visualization requires Main.grid_length or number_of_cells/cell_length",
                "2D 可视化需要 Main.grid_length 或 number_of_cells/cell_length",
            )
        grid_length = [n_cells[0] * cell_length[0], n_cells[1] * cell_length[1]]

    scale, unit_label = _get_length_scale_info(main, length_unit)
    x_range_raw = xlim or (0.0, float(grid_length[0]))
    y_range_raw = ylim or (0.0, float(grid_length[1]))
    x_range = (x_range_raw[0] * scale, x_range_raw[1] * scale)
    y_range = (y_range_raw[0] * scale, y_range_raw[1] * scale)
    # Profiles are always evaluated in Smilei normalized coordinates.  Only
    # the plotted extent is converted to the requested display unit.
    x = np.linspace(x_range_raw[0], x_range_raw[1], int(nx))
    y = np.linspace(y_range_raw[0], y_range_raw[1], int(ny))
    x_mesh, y_mesh = np.meshgrid(x, y, indexing="xy")

    density_maps: List[Tuple[str, Any]] = []
    errors: List[str] = []
    total_density = np.zeros_like(x_mesh, dtype=float)
    for sp in selected_species:
        name = _get_param(sp, "name", "unnamed")
        profile = _get_param(sp, "number_density")
        try:
            density = _evaluate_profile_2d(profile, x_mesh, y_mesh, np)
        except Exception as exc:  # noqa: BLE001 - keep visualizer robust for user profiles
            errors.append(f"{name}: {exc}")
            continue
        density = np.asarray(density, dtype=float)
        density = np.where(np.isfinite(density), density, 0.0)
        density = np.maximum(density, 0.0)
        density_maps.append((str(name), density))
        total_density += density

    if not density_maps:
        raise ValidationError(
            "All Species.number_density profiles failed to evaluate: " + "; ".join(errors),
            "所有 Species.number_density 剖面都无法计算：" + "；".join(errors),
        )

    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if plt is None or LogNorm is None:
        _save_basic_density_png(
            output_path,
            total_density,
            density_maps,
            log_scale=log_scale,
            threshold_fraction=threshold_fraction,
            np=np,
        )
        _write_basic_density_metadata(
            output_path, density_maps, x_range, y_range, errors, unit_label=unit_label
        )
        return output_path

    positive = total_density[total_density > 0.0]
    fig, ax = plt.subplots(figsize=(9.0, 5.0), constrained_layout=True)
    if positive.size and log_scale:
        vmin = max(float(positive.min()), float(positive.max()) * threshold_fraction)
        image = ax.imshow(
            total_density,
            origin="lower",
            extent=[x_range[0], x_range[1], y_range[0], y_range[1]],
            aspect="auto",
            norm=LogNorm(vmin=vmin, vmax=float(positive.max())),
            cmap="magma",
        )
    else:
        image = ax.imshow(
            total_density,
            origin="lower",
            extent=[x_range[0], x_range[1], y_range[0], y_range[1]],
            aspect="auto",
            cmap="magma",
        )

    colors = plt.rcParams["axes.prop_cycle"].by_key().get("color", [])
    for i, (name, density) in enumerate(density_maps):
        max_density = float(density.max())
        if max_density <= 0.0:
            continue
        level = max_density * max(threshold_fraction, 1e-12)
        ax.contour(
            x_mesh * scale,
            y_mesh * scale,
            density,
            levels=[level],
            colors=[colors[i % len(colors)] if colors else "white"],
            linewidths=1.0,
        )
        ax.plot(
            [],
            [],
            color=colors[i % len(colors)] if colors else "white",
            linewidth=1.0,
            label=name,
        )

    ax.set_title(title or "Species number_density geometry")
    ax.set_xlabel(f"x ({unit_label})")
    ax.set_ylabel(f"y ({unit_label})")
    ax.legend(loc="upper right", fontsize=8)
    fig.colorbar(image, ax=ax, label="sum(number_density)")
    if errors:
        ax.text(
            0.01,
            0.01,
            f"Skipped {len(errors)} profile(s)",
            transform=ax.transAxes,
            fontsize=8,
            color="white",
            ha="left",
            va="bottom",
        )

    fig.savefig(output_path, dpi=dpi)
    if show:
        plt.show()
    plt.close(fig)
    return output_path


def visualize_species_density_images_2d(
    main: Optional[Any] = None,
    *,
    species: Optional[Sequence[Union[str, Any]]] = None,
    nx: int = 800,
    ny: int = 400,
    output: Union[str, Path] = "smilei_geometry_2d.png",
    xlim: Optional[Tuple[float, float]] = None,
    ylim: Optional[Tuple[float, float]] = None,
    log_scale: bool = True,
    threshold_fraction: float = 1e-6,
    show: bool = False,
    dpi: int = 150,
    length_unit: str = "normalized",
    title: Optional[str] = None,
) -> List[Path]:
    """Save one simple 2D number_density image for each selected Species.

    Set ``length_unit`` to ``"um"``, ``"mm"``, ``"nm"`` or ``"m"`` to draw axes in
    physical units instead of Smilei normalized units.
    """
    main = _require_main(main)
    geometry = _get_param(main, "geometry")
    if geometry != "2Dcartesian":
        raise ValidationError(
            f"visualize_species_density_images_2d only supports 2Dcartesian, got {geometry!r}",
            f"visualize_species_density_images_2d 目前只支持 2Dcartesian，得到 {geometry!r}",
        )

    try:
        import numpy as np
    except ImportError as exc:
        raise ImportError(
            "visualize_species_density_images_2d requires numpy. "
            "Install it in the environment used to run the namelist."
        ) from exc

    try:
        import matplotlib.pyplot as plt
        from matplotlib.colors import LogNorm
    except ImportError:
        plt = None
        LogNorm = None

    selected_species = _resolve_species(species)
    if not selected_species:
        raise ValidationError(
            "No Species blocks with number_density are available for visualization",
            "没有可用于可视化的 Species.number_density 设置",
        )

    x_range, y_range, x_mesh, y_mesh = _build_2d_sampling_grid(
        main, xlim, ylim, nx, ny, np, length_unit=length_unit
    )
    _, unit_label = _get_length_scale_info(main, length_unit)
    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_paths: List[Path] = []
    use_exact_output = len(selected_species) == 1

    for sp in selected_species:
        name = str(_get_param(sp, "name", "unnamed"))
        profile = _get_param(sp, "number_density")
        try:
            density = _evaluate_profile_2d(profile, x_mesh, y_mesh, np)
        except Exception as exc:  # noqa: BLE001 - keep visualizer robust for user profiles
            print(f"Skip {name}: failed to evaluate number_density: {exc}")
            continue
        density = np.asarray(density, dtype=float)
        density = np.where(np.isfinite(density), density, 0.0)
        density = np.maximum(density, 0.0)

        if np.max(density) <= 0.0:
            print(f"Skip {name}: number_density evaluates to zero everywhere (stub or empty profile)")
            continue

        species_output = output_path if use_exact_output else _species_output_path(output_path, name)
        if plt is None or LogNorm is None:
            _save_basic_density_png(
                species_output,
                density,
                [(name, density)],
                log_scale=log_scale,
                threshold_fraction=threshold_fraction,
                np=np,
            )
            _write_basic_density_metadata(
                species_output, [(name, density)], x_range, y_range, [], unit_label=unit_label
            )
        else:
            _save_matplotlib_species_density(
                species_output,
                name,
                density,
                x_range,
                y_range,
                plt,
                LogNorm,
                log_scale=log_scale,
                threshold_fraction=threshold_fraction,
                show=show,
                dpi=dpi,
                unit_label=unit_label,
                title=(f"{title} — {name}" if title and len(selected_species) > 1 else title),
            )
        output_paths.append(species_output)

    if not output_paths:
        raise ValidationError(
            "All selected Species.number_density profiles failed to evaluate",
            "所有选中的 Species.number_density 剖面都无法计算",
        )
    return output_paths


def _resolve_species(species: Optional[Sequence[Union[str, Any]]]) -> List[Any]:
    all_species = [sp for sp in get_blocks("Species") if _get_param(sp, "number_density") is not None]
    if species is None:
        return all_species

    selected: List[Any] = []
    by_name = {_get_param(sp, "name"): sp for sp in all_species}
    for item in species:
        if isinstance(item, str):
            sp = by_name.get(item)
            if sp is not None:
                selected.append(sp)
        else:
            selected.append(item)
    return selected


def _build_2d_sampling_grid(
    main: Any,
    xlim: Optional[Tuple[float, float]],
    ylim: Optional[Tuple[float, float]],
    nx: int,
    ny: int,
    np: Any,
    length_unit: str = "normalized",
) -> Tuple[Tuple[float, float], Tuple[float, float], Any, Any]:
    grid_length = _get_param(main, "grid_length")
    if grid_length is None or len(grid_length) < 2:
        n_cells = compute_number_of_cells(main)
        cell_length = _get_param(main, "cell_length")
        if n_cells is None or cell_length is None or len(n_cells) < 2:
            raise ValidationError(
                "2D visualization requires Main.grid_length or number_of_cells/cell_length",
                "2D 可视化需要 Main.grid_length 或 number_of_cells/cell_length",
            )
        grid_length = [n_cells[0] * cell_length[0], n_cells[1] * cell_length[1]]

    scale, _ = _get_length_scale_info(main, length_unit)
    x_range_raw = xlim or (0.0, float(grid_length[0]))
    y_range_raw = ylim or (0.0, float(grid_length[1]))
    x_range = (x_range_raw[0] * scale, x_range_raw[1] * scale)
    y_range = (y_range_raw[0] * scale, y_range_raw[1] * scale)
    # Keep the sampling mesh normalized; x_range/y_range are display extents.
    x = np.linspace(x_range_raw[0], x_range_raw[1], int(nx))
    y = np.linspace(y_range_raw[0], y_range_raw[1], int(ny))
    x_mesh, y_mesh = np.meshgrid(x, y, indexing="xy")
    return x_range, y_range, x_mesh, y_mesh


def _evaluate_profile_2d(profile: Any, x_mesh: Any, y_mesh: Any, np: Any) -> Any:
    if profile is None:
        return np.zeros_like(x_mesh, dtype=float)
    if isinstance(profile, (int, float)):
        return np.full_like(x_mesh, float(profile), dtype=float)
    if callable(profile):
        last_error: Optional[Exception] = None
        for args in ((x_mesh, y_mesh), (x_mesh, y_mesh, 0.0), (x_mesh,), ()):
            try:
                value = profile(*args)
            except TypeError as exc:
                last_error = exc
                continue
            if value is None:
                continue
            if isinstance(value, (int, float)):
                return np.full_like(x_mesh, float(value), dtype=float)
            return value
        if last_error is not None:
            raise last_error
        # All attempts returned None (e.g. stub profiles): treat as zero density.
        return np.zeros_like(x_mesh, dtype=float)
    raise TypeError(f"Unsupported number_density profile type: {type(profile).__name__}")


def _species_output_path(output_path: Path, species_name: str) -> Path:
    safe_name = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in species_name).strip("_")
    safe_name = safe_name or "species"
    suffix = output_path.suffix or ".png"
    stem = output_path.stem if output_path.suffix else output_path.name
    return output_path.with_name(f"{stem}_{safe_name}{suffix}")


def _save_matplotlib_species_density(
    output_path: Path,
    species_name: str,
    density: Any,
    x_range: Tuple[float, float],
    y_range: Tuple[float, float],
    plt: Any,
    LogNorm: Any,
    *,
    log_scale: bool,
    threshold_fraction: float,
    show: bool,
    dpi: int,
    unit_label: str = "normalized",
    title: Optional[str] = None,
) -> None:
    positive = density[density > 0.0]
    fig, ax = plt.subplots(figsize=(8.0, 5.0), constrained_layout=True)
    if positive.size and log_scale:
        vmax = float(positive.max())
        vmin = max(float(positive.min()), vmax * threshold_fraction)
        image = ax.imshow(
            density,
            origin="lower",
            extent=[x_range[0], x_range[1], y_range[0], y_range[1]],
            aspect="auto",
            norm=LogNorm(vmin=vmin, vmax=vmax),
            cmap="magma",
        )
    else:
        image = ax.imshow(
            density,
            origin="lower",
            extent=[x_range[0], x_range[1], y_range[0], y_range[1]],
            aspect="auto",
            cmap="magma",
        )
    ax.set_title(title or species_name)
    ax.set_xlabel(f"x ({unit_label})")
    ax.set_ylabel(f"y ({unit_label})")
    fig.colorbar(image, ax=ax, label="number_density")
    fig.savefig(output_path, dpi=dpi)
    if show:
        plt.show()
    plt.close(fig)


def _product(values: Sequence[Any]) -> int:
    result = 1
    for value in values:
        result *= int(value)
    return result


def _save_basic_density_png(
    output_path: Path,
    density: Any,
    density_maps: Sequence[Tuple[str, Any]],
    *,
    log_scale: bool,
    threshold_fraction: float,
    np: Any,
) -> None:
    data = np.asarray(density, dtype=float)
    positive = data[data > 0.0]
    if positive.size == 0:
        normalized = np.zeros_like(data, dtype=float)
    elif log_scale:
        vmax = float(positive.max())
        vmin = max(float(positive.min()), vmax * threshold_fraction)
        clipped = np.clip(data, vmin, vmax)
        normalized = (np.log10(clipped) - np.log10(vmin)) / (np.log10(vmax) - np.log10(vmin) or 1.0)
        normalized = np.where(data > 0.0, normalized, 0.0)
    else:
        vmax = float(positive.max())
        normalized = np.clip(data / (vmax or 1.0), 0.0, 1.0)

    rgb = _simple_heatmap(normalized, np)
    for i, (_name, sp_density) in enumerate(density_maps):
        max_density = float(np.max(sp_density))
        if max_density <= 0.0:
            continue
        mask = sp_density >= max_density * max(threshold_fraction, 1e-12)
        edge = _mask_edges(mask, np)
        color = _basic_contour_color(i)
        rgb[edge] = color

    _write_png_rgb(output_path, rgb[::-1])


def _simple_heatmap(values: Any, np: Any) -> Any:
    values = np.clip(values, 0.0, 1.0)
    red = np.clip(3.5 * values - 1.0, 0.0, 1.0)
    green = np.clip(3.5 * values - 0.8, 0.0, 1.0)
    blue = np.clip(1.5 - 3.0 * values, 0.0, 1.0)
    rgb = np.stack([red, green, blue], axis=-1)
    return (rgb * 255.0).astype("uint8")


def _mask_edges(mask: Any, np: Any) -> Any:
    edge = np.zeros_like(mask, dtype=bool)
    edge[1:, :] |= mask[1:, :] != mask[:-1, :]
    edge[:-1, :] |= mask[1:, :] != mask[:-1, :]
    edge[:, 1:] |= mask[:, 1:] != mask[:, :-1]
    edge[:, :-1] |= mask[:, 1:] != mask[:, :-1]
    return edge


def _basic_contour_color(index: int) -> Tuple[int, int, int]:
    colors = (
        (255, 255, 255),
        (0, 210, 255),
        (255, 220, 0),
        (255, 80, 160),
        (130, 255, 120),
        (200, 150, 255),
    )
    return colors[index % len(colors)]


def _write_png_rgb(path: Path, rgb: Any) -> None:
    height, width, channels = rgb.shape
    if channels != 3:
        raise ValueError("RGB image must have three channels")

    raw = b"".join(b"\x00" + rgb[row].tobytes() for row in range(height))

    def chunk(kind: bytes, payload: bytes) -> bytes:
        return (
            struct.pack(">I", len(payload))
            + kind
            + payload
            + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)
        )

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk("IHDR".encode("ascii"), struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    png += chunk("IDAT".encode("ascii"), zlib.compress(raw, level=6))
    png += chunk("IEND".encode("ascii"), b"")
    path.write_bytes(png)


def _write_basic_density_metadata(
    output_path: Path,
    density_maps: Sequence[Tuple[str, Any]],
    x_range: Tuple[float, float],
    y_range: Tuple[float, float],
    errors: Sequence[str],
    unit_label: str = "normalized",
) -> None:
    lines = [
        "Basic Smilei 2D density visualization metadata",
        f"image: {output_path.name}",
        f"length_unit: {unit_label}",
        f"x_range: {_plain_range(x_range)}",
        f"y_range: {_plain_range(y_range)}",
        "species:",
    ]
    for name, density in density_maps:
        lines.append(f"- {name}: max={float(density.max()):.12g}")
    if errors:
        lines.append("skipped_profiles:")
        lines.extend(f"- {err}" for err in errors)
    output_path.with_suffix(output_path.suffix + ".txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _plain_range(value: Tuple[float, float]) -> Tuple[float, float]:
    return (float(value[0]), float(value[1]))
