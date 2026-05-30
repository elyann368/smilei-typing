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
        "from typing import Any, Callable, Dict, List, Literal, Optional, Sequence, Tuple, Union",
        "from .blocks import SmileiBlock, Profile, TimeSelection",
        "",
    ]
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            if node.name == "SmileiBlock":
                continue  # imported from blocks
            lines.append(class_to_pyi(node))
    Path(output_path).write_text("\n".join(lines), encoding="utf-8")
    print(f"Generated {output_path}")


if __name__ == "__main__":
    generate_pyi(
        "smilei_typing/blocks.py",
        "smilei_typing/blocks.pyi",
    )
