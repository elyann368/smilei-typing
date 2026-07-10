"""Subprocess worker used by the Smilei Inspector desktop application."""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import math
import os
import sys
import traceback
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from .diagnostics import (
    _get_length_scale_info,
    format_main_diagnostics,
    infer_target_window,
    load_namelist,
    prepare_matplotlib_cache,
    visualize_species_density_2d,
    visualize_species_density_images_2d,
)
from .i18n import set_language
from .registry import get_blocks, get_validation_errors, latest_block
from .validators import compute_number_of_cells


RESULT_PREFIX = "__SMILEI_INSPECTOR_RESULT__"
_DLL_DIRECTORIES: List[Any] = []


def configure_user_packages() -> Optional[Path]:
    """Add the app's persistent, user-managed package directory to imports."""
    configured = os.environ.get("SMILEI_INSPECTOR_PACKAGES", "").strip()
    if not configured:
        return None
    target = Path(configured).expanduser().resolve()
    target.mkdir(parents=True, exist_ok=True)
    target_text = str(target)
    if target_text not in sys.path:
        sys.path.insert(0, target_text)
    if os.name == "nt" and hasattr(os, "add_dll_directory"):
        try:
            _DLL_DIRECTORIES.append(os.add_dll_directory(target_text))
        except OSError:
            pass
    return target


@contextlib.contextmanager
def _working_directory(path: Path):
    previous = Path.cwd()
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(previous)


def _exception_payload(exc: BaseException, console: str = "") -> Dict[str, Any]:
    payload: Dict[str, Any] = {
        "ok": False,
        "error_type": type(exc).__name__,
        "message": str(exc) or repr(exc),
        "traceback": "".join(traceback.format_exception(type(exc), exc, exc.__traceback__)),
        "console": console,
    }
    if isinstance(exc, SyntaxError):
        payload.update(
            {
                "line": exc.lineno,
                "column": exc.offset,
                "source_line": (exc.text or "").rstrip(),
            }
        )
    return payload


def _load_for_app(input_path: Path) -> tuple[Dict[str, Any], str]:
    captured = io.StringIO()
    with _working_directory(input_path.parent), contextlib.redirect_stdout(captured), contextlib.redirect_stderr(captured):
        namespace = load_namelist(input_path)
    return namespace, captured.getvalue()


def check_namelist(input_file: str | Path, *, language: str = "zh") -> Dict[str, Any]:
    """Execute and validate a namelist, returning JSON-serializable details."""
    set_language(language)
    configure_user_packages()
    input_path = Path(input_file).expanduser().resolve()
    if not input_path.is_file():
        message = f"找不到 namelist：{input_path}" if language == "zh" else f"Namelist not found: {input_path}"
        return _exception_payload(FileNotFoundError(message))

    try:
        namespace, console = _load_for_app(input_path)
        main = latest_block("Main")
        if main is None:
            raise ValueError(
                "namelist 执行完成，但没有创建 Main(...) 块"
                if language == "zh"
                else "The namelist completed without creating a Main(...) block"
            )

        blocks = get_blocks()
        block_locations = [
            {
                "type": type(block).__name__,
                "name": str(block.get("name", "") or ""),
                "file": getattr(block, "_source_file", None),
                "line": getattr(block, "_source_line", None),
            }
            for block in blocks
        ]
        species = [
            str(block.get("name", "unnamed"))
            for block in get_blocks("Species")
            if block.get("number_density") is not None
        ]
        validation_errors = [str(error) for error in get_validation_errors()]
        geometry = str(main.get("geometry", ""))
        summary = format_main_diagnostics(main)
        grid_length = _main_grid_length_2d(main)
        return {
            "ok": not validation_errors,
            "path": str(input_path),
            "geometry": geometry,
            "summary": summary,
            "console": console,
            "validation_errors": validation_errors,
            "species": species,
            "block_counts": dict(Counter(type(block).__name__ for block in blocks)),
            "block_locations": block_locations,
            "grid_length": grid_length,
            "length_scales": _length_scales_for_ui(main, namespace) if grid_length else {"normalized": 1.0},
            "namespace_keys": sorted(key for key in namespace if not key.startswith("__")),
        }
    except BaseException as exc:  # also turn SystemExit from a namelist into a useful error
        return _exception_payload(exc, locals().get("console", ""))


def _main_grid_length_2d(main: Any) -> Optional[List[float]]:
    grid_length = main.get("grid_length")
    if grid_length is not None and len(grid_length) >= 2:
        return [float(grid_length[0]), float(grid_length[1])]
    n_cells = compute_number_of_cells(main)
    cell_length = main.get("cell_length")
    if n_cells is None or cell_length is None or len(n_cells) < 2 or len(cell_length) < 2:
        return None
    return [float(n_cells[0]) * float(cell_length[0]), float(n_cells[1]) * float(cell_length[1])]


def _length_scales_for_ui(main: Any, namespace: Dict[str, Any]) -> Dict[str, float]:
    scales = {"normalized": 1.0}
    for unit in ("um", "nm", "mm", "m"):
        actual, _warnings = _resolve_visualization_unit(main, namespace, unit, language="en")
        if actual != unit:
            continue
        try:
            scale, _label = _get_length_scale_info(main, unit)
        except Exception:
            continue
        scales[unit] = float(scale)
    return scales


def visualize_namelist(
    input_file: str | Path,
    *,
    species: Optional[Sequence[str]] = None,
    overlay: bool = True,
    output_dir: str | Path,
    output_file: str | Path | None = None,
    length_unit: str = "normalized",
    full_box: bool = False,
    xlim: Optional[Sequence[float]] = None,
    ylim: Optional[Sequence[float]] = None,
    title: Optional[str] = None,
    dpi: int = 150,
    nx: int = 900,
    ny: int = 480,
    language: str = "zh",
) -> Dict[str, Any]:
    """Load a namelist and render selected 2D species density profiles."""
    set_language(language)
    configure_user_packages()
    prepare_matplotlib_cache()
    input_path = Path(input_file).expanduser().resolve()
    output_path = Path(output_dir).expanduser().resolve()
    output_path.mkdir(parents=True, exist_ok=True)

    try:
        namespace, console = _load_for_app(input_path)
        main = latest_block("Main")
        if main is None:
            raise ValueError(
                "namelist 执行完成，但没有创建 Main(...) 块"
                if language == "zh"
                else "The namelist completed without creating a Main(...) block"
            )
        if main.get("geometry") != "2Dcartesian":
            geometry = main.get("geometry")
            raise ValueError(
                f"靶材可视化只支持 Main.geometry='2Dcartesian'，当前为 {geometry!r}"
                if language == "zh"
                else f"Target visualization only supports Main.geometry='2Dcartesian'; got {geometry!r}"
            )

        actual_length_unit, unit_warnings = _resolve_visualization_unit(
            main, namespace, length_unit, language=language
        )

        raw_xlim = tuple(float(value) for value in xlim) if xlim is not None else None
        raw_ylim = tuple(float(value) for value in ylim) if ylim is not None else None
        if raw_xlim is not None and len(raw_xlim) != 2:
            raise ValueError("--xlim requires exactly two values")
        if raw_ylim is not None and len(raw_ylim) != 2:
            raise ValueError("--ylim requires exactly two values")
        if raw_xlim is None or raw_ylim is None:
            inferred_xlim = inferred_ylim = None
            if not full_box:
                inferred_xlim, inferred_ylim = infer_target_window(namespace)
            raw_xlim = raw_xlim or inferred_xlim
            raw_ylim = raw_ylim or inferred_ylim

        normalized_xlim = _display_range_to_normalized(main, raw_xlim, actual_length_unit)
        normalized_ylim = _display_range_to_normalized(main, raw_ylim, actual_length_unit)

        base_output = (
            Path(output_file).expanduser().resolve()
            if output_file is not None
            else output_path / ("target_overlay.png" if overlay else "target.png")
        )
        base_output.parent.mkdir(parents=True, exist_ok=True)
        if overlay:
            images: List[Path] = [
                visualize_species_density_2d(
                    main,
                    species=species,
                    output=base_output,
                    xlim=normalized_xlim,
                    ylim=normalized_ylim,
                    length_unit=actual_length_unit,
                    dpi=dpi,
                    title=title,
                    nx=nx,
                    ny=ny,
                )
            ]
        else:
            images = visualize_species_density_images_2d(
                main,
                species=species,
                output=base_output,
                xlim=normalized_xlim,
                ylim=normalized_ylim,
                length_unit=actual_length_unit,
                dpi=dpi,
                title=title,
                nx=nx,
                ny=ny,
            )

        return {
            "ok": True,
            "path": str(input_path),
            "console": console,
            "images": [str(path.resolve()) for path in images],
            "overlay": overlay,
            "species": list(species or []),
            "length_unit": actual_length_unit,
            "warnings": unit_warnings,
            "xlim": list(raw_xlim) if raw_xlim else None,
            "ylim": list(raw_ylim) if raw_ylim else None,
            "title": title,
            "dpi": dpi,
        }
    except BaseException as exc:
        return _exception_payload(exc, locals().get("console", ""))


def _display_range_to_normalized(
    main: Any,
    values: Optional[tuple[float, float]],
    length_unit: str,
) -> Optional[tuple[float, float]]:
    if values is None or length_unit == "normalized":
        return values
    scale, _ = _get_length_scale_info(main, length_unit)
    if scale == 0:
        return values
    return (values[0] / scale, values[1] / scale)


def _resolve_visualization_unit(
    main: Any,
    namespace: Dict[str, Any],
    requested: str,
    *,
    language: str = "zh",
) -> tuple[str, List[str]]:
    """Infer a physical reference frequency or gracefully use normalized axes."""
    if requested == "normalized":
        return requested, []
    try:
        if float(main.get("reference_angular_frequency_SI", 0.0) or 0.0) > 0.0:
            return requested, []
    except (TypeError, ValueError):
        pass

    for key in ("wavelength_SI", "laser_wavelength_SI", "lambda0_SI", "lambda_SI"):
        value = namespace.get(key)
        try:
            wavelength = float(value)
        except (TypeError, ValueError):
            continue
        if wavelength <= 0.0:
            continue
        omega = math.tau * 299792458.0 / wavelength
        if hasattr(main, "_params"):
            main._params["reference_angular_frequency_SI"] = omega
        warning = (
            f"Main 未设置参考角频率；已根据 {key}={wavelength:.12g} m 自动推导。"
            if language == "zh"
            else f"Main has no reference angular frequency; inferred it from {key}={wavelength:.12g} m."
        )
        return requested, [warning]

    warning = (
        "Main 未设置 reference_angular_frequency_SI，脚本中也未找到 wavelength_SI；"
        "本次可视化已自动改用归一化坐标。"
        if language == "zh"
        else "Main has no reference_angular_frequency_SI and no wavelength_SI was found; "
        "this visualization uses normalized coordinates instead."
    )
    return "normalized", [warning]


def install_package(requirement: str, target_dir: str | Path, *, language: str = "zh") -> Dict[str, Any]:
    """Install a PyPI requirement or local archive into the persistent app target."""
    target = Path(target_dir).expanduser().resolve()
    target.mkdir(parents=True, exist_ok=True)
    captured = io.StringIO()
    try:
        # distlib only knows standard filesystem/zip loaders.  PyInstaller's
        # one-file importer is resource-capable too, so register it explicitly.
        import pip._vendor.distlib as distlib_package
        from pip._vendor.distlib import resources as distlib_resources

        distlib_resources.register_finder(
            distlib_package.__loader__,
            distlib_resources.ResourceFinder,
        )
        from pip._internal.cli.main import main as pip_main

        with contextlib.redirect_stdout(captured), contextlib.redirect_stderr(captured):
            exit_code = pip_main(
                [
                    "install",
                    "--disable-pip-version-check",
                    "--no-warn-script-location",
                    "--upgrade",
                    "--target",
                    str(target),
                    requirement,
                ]
            )
        if exit_code:
            raise RuntimeError(
                f"pip 安装失败，退出码 {exit_code}"
                if language == "zh"
                else f"pip installation failed with exit code {exit_code}"
            )
        return {
            "ok": True,
            "requirement": requirement,
            "target": str(target),
            "console": captured.getvalue(),
        }
    except BaseException as exc:
        return _exception_payload(exc, captured.getvalue())


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Smilei Inspector worker")
    parser.add_argument("--result-file", help="Write the JSON result to this file")
    parser.add_argument("--language", choices=("zh", "en"), default="zh")
    subparsers = parser.add_subparsers(dest="action", required=True)

    check_parser = subparsers.add_parser("check")
    check_parser.add_argument("input_file")

    viz_parser = subparsers.add_parser("visualize")
    viz_parser.add_argument("input_file")
    viz_parser.add_argument("--output-dir", required=True)
    viz_parser.add_argument("--output-file")
    viz_parser.add_argument("--species", action="append")
    viz_parser.add_argument("--overlay", action="store_true")
    viz_parser.add_argument("--unit", default="normalized", choices=("normalized", "um", "mm", "nm", "m"))
    viz_parser.add_argument("--full-box", action="store_true")
    viz_parser.add_argument("--xlim", nargs=2, type=float)
    viz_parser.add_argument("--ylim", nargs=2, type=float)
    viz_parser.add_argument("--title")
    viz_parser.add_argument("--dpi", type=int, default=150)
    viz_parser.add_argument("--nx", type=int, default=900)
    viz_parser.add_argument("--ny", type=int, default=480)

    install_parser = subparsers.add_parser("install-package")
    install_parser.add_argument("--target", required=True)
    install_parser.add_argument("requirement")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = _build_parser().parse_args(argv)
    if args.action == "check":
        result = check_namelist(args.input_file, language=args.language)
    elif args.action == "visualize":
        result = visualize_namelist(
            args.input_file,
            species=args.species,
            overlay=args.overlay,
            output_dir=args.output_dir,
            output_file=args.output_file,
            length_unit=args.unit,
            full_box=args.full_box,
            xlim=args.xlim,
            ylim=args.ylim,
            title=args.title,
            dpi=args.dpi,
            nx=args.nx,
            ny=args.ny,
            language=args.language,
        )
    else:
        result = install_package(args.requirement, args.target, language=args.language)
    encoded = json.dumps(result, ensure_ascii=False)
    if args.result_file:
        Path(args.result_file).write_text(encoded, encoding="utf-8")
    else:
        print(RESULT_PREFIX + encoded)
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
