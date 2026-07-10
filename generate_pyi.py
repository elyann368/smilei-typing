"""Generate blocks.pyi from blocks.py using AST."""
from __future__ import annotations

import ast
import sys
from pathlib import Path


def get_source(filename: str) -> str:
    return Path(filename).read_text(encoding="utf-8")


def class_to_pyi(node: ast.ClassDef) -> str:
    lines: list[str] = []
    bases = ", ".join(ast.unparse(base) for base in node.bases) if node.bases else "SmileiBlock"
    lines.append(f"class {node.name}({bases}):")
    doc = ast.get_docstring(node)
    if doc:
        lines.append(f'    """{doc}"""')
    # Find __init__
    init_found = False
    for item in node.body:
        if isinstance(item, ast.FunctionDef) and item.name == "__init__":
            init_found = True
            args_str = ast.unparse(item.args)
            # Build decorator list (skip @validate)
            decs = []
            for dec in item.decorator_list:
                dec_name = ast.unparse(dec)
                if not dec_name.startswith("validate"):
                    decs.append(f"    @{dec_name}")
            for d in decs:
                lines.append(d)
            ret = ast.unparse(item.returns) if item.returns else "None"
            lines.append(f"    def __init__({args_str}) -> {ret}: ...")
            break
    if not init_found:
        lines.append("    ...")
    lines.append("")
    return "\n".join(lines)


def generate_pyi(source_path: str, output_path: str) -> None:
    source = get_source(source_path)
    tree = ast.parse(source)
    lines: list[str] = [
        "from pathlib import Path",
        "from typing import Any, Callable, Dict, List, Literal, Optional, Sequence, Tuple, Union",
        "",
        "Profile = Union[float, Callable[..., Any], str]",
        "TimeSelection = Union[int, float, Sequence[Union[int, float]]]",
        "",
        "class SmileiBlock:",
        "    def __init__(self, **kwargs: Any) -> None: ...",
        "    def __getitem__(self, key: str) -> Any: ...",
        "    def get(self, key: str, default: Any = ...) -> Any: ...",
        "",
    ]
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            if node.name == "SmileiBlock":
                continue  # imported from blocks
            lines.append(class_to_pyi(node))
    lines.extend(
        [
            "def get_patch_grid_summary(main: Optional[Any]=None) -> Dict[str, Any]: ...",
            "def get_main_diagnostics(main: Optional[Any]=None) -> Dict[str, Any]: ...",
            "def format_main_diagnostics(main: Optional[Any]=None) -> str: ...",
            "def print_main_diagnostics(main: Optional[Any]=None) -> None: ...",
            "def inspect_namelist(input_file: Union[str, Path], *, viz: Union[bool, Tuple]=True, species: Optional[Sequence[str]]=None, output: Union[str, Path]='smilei_geometry_2d.png', nx: int=1000, ny: int=420, xlim: Optional[Tuple[float, float]]=None, ylim: Optional[Tuple[float, float]]=None, full_box: bool=False, length_unit: str='normalized', show_validation_errors: bool=True) -> Optional[List[Path]]: ...",
            "def load_namelist(input_file: Union[str, Path]) -> Dict[str, Any]: ...",
            "def infer_target_window(namespace: Dict[str, Any]) -> Tuple[Optional[Tuple[float, float]], Optional[Tuple[float, float]]]: ...",
            "def prepare_matplotlib_cache() -> None: ...",
            "def print_validation_errors() -> None: ...",
            "def visualize_species_density_images_2d(main: Optional[Any]=None, *, species: Optional[Sequence[Union[str, Any]]]=None, nx: int=800, ny: int=400, output: Union[str, Path]='smilei_geometry_2d.png', xlim: Optional[Tuple[float, float]]=None, ylim: Optional[Tuple[float, float]]=None, log_scale: bool=True, threshold_fraction: float=1e-06, show: bool=False, dpi: int=150, length_unit: str='normalized', title: Optional[str]=None) -> List[Path]: ...",
            "def visualize_species_density_2d(main: Optional[Any]=None, *, species: Optional[Sequence[Union[str, Any]]]=None, nx: int=800, ny: int=400, output: Union[str, Path]='smilei_geometry_2d.png', xlim: Optional[Tuple[float, float]]=None, ylim: Optional[Tuple[float, float]]=None, log_scale: bool=True, threshold_fraction: float=1e-06, show: bool=False, dpi: int=150, length_unit: str='normalized', title: Optional[str]=None) -> Path: ...",
            "def get_blocks(kind: Optional[Union[str, type]]=None) -> List[Any]: ...",
            "def latest_block(kind: Union[str, type]) -> Optional[Any]: ...",
            "def clear_registry() -> None: ...",
            "def get_validation_errors() -> List[Any]: ...",
            "def clear_validation_errors() -> None: ...",
        ]
    )
    Path(output_path).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Generated {output_path}")


if __name__ == "__main__":
    generate_pyi(
        "smilei_typing/blocks.py",
        "smilei_typing/blocks.pyi",
    )
