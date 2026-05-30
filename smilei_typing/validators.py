"""Runtime validators for Smilei namelist parameters."""
from __future__ import annotations

import math
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple, Union

from .i18n import get_language


class ValidationError(Exception):
    """Raised when a namelist parameter fails validation."""

    def __init__(self, message_en: str, message_zh: str = "") -> None:
        self.message_en = message_en
        self.message_zh = message_zh
        super().__init__(message_en if get_language() == "en" else (message_zh or message_en))


# ---------------------------------------------------------------------------
# Basic rule factories
# ---------------------------------------------------------------------------

def one_of(*values: Any) -> Callable[[Any], None]:
    """Require value to be one of the given options."""
    allowed = set(values)
    vals_str = ", ".join(repr(v) for v in values)

    def check(value: Any) -> None:
        if value not in allowed:
            raise ValidationError(
                f"Value {value!r} is not allowed. Must be one of: {vals_str}",
                f"值 {value!r} 不被允许。必须是以下之一: {vals_str}",
            )

    return check


def is_type(*types: type) -> Callable[[Any], None]:
    """Require value to be an instance of one of the given types."""
    def check(value: Any) -> None:
        if not isinstance(value, types):
            type_names = " or ".join(t.__name__ for t in types)
            raise ValidationError(
                f"Expected type {type_names}, got {type(value).__name__}",
                f"期望类型 {type_names}，得到 {type(value).__name__}",
            )

    return check


def is_positive(allow_zero: bool = False) -> Callable[[Any], None]:
    """Require a numeric value to be positive (or non-negative)."""
    def check(value: Any) -> None:
        if not isinstance(value, (int, float)):
            raise ValidationError(
                f"Expected a number, got {type(value).__name__}",
                f"期望数值，得到 {type(value).__name__}",
            )
        if allow_zero:
            if value < 0:
                raise ValidationError(
                    f"Value must be >= 0, got {value}",
                    f"值必须 >= 0，得到 {value}",
                )
        else:
            if value <= 0:
                raise ValidationError(
                    f"Value must be > 0, got {value}",
                    f"值必须 > 0，得到 {value}",
                )

    return check


def in_range(
    low: Optional[float] = None,
    high: Optional[float] = None,
    low_inclusive: bool = True,
    high_inclusive: bool = True,
) -> Callable[[Any], None]:
    """Require a numeric value to lie within a range."""
    def check(value: Any) -> None:
        if not isinstance(value, (int, float)):
            raise ValidationError(
                f"Expected a number, got {type(value).__name__}",
                f"期望数值，得到 {type(value).__name__}",
            )
        if low is not None:
            if low_inclusive and value < low:
                raise ValidationError(
                    f"Value must be >= {low}, got {value}",
                    f"值必须 >= {low}，得到 {value}",
                )
            if not low_inclusive and value <= low:
                raise ValidationError(
                    f"Value must be > {low}, got {value}",
                    f"值必须 > {low}，得到 {value}",
                )
        if high is not None:
            if high_inclusive and value > high:
                raise ValidationError(
                    f"Value must be <= {high}, got {value}",
                    f"值必须 <= {high}，得到 {value}",
                )
            if not high_inclusive and value >= high:
                raise ValidationError(
                    f"Value must be < {high}, got {value}",
                    f"值必须 < {high}，得到 {value}",
                )

    return check


def is_power_of_2() -> Callable[[Any], None]:
    """Require an integer to be a power of 2."""
    def check(value: Any) -> None:
        if not isinstance(value, int) or value <= 0:
            raise ValidationError(
                f"Expected a positive integer, got {value!r}",
                f"期望正整数，得到 {value!r}",
            )
        if value & (value - 1):
            raise ValidationError(
                f"Value {value} is not a power of 2",
                f"值 {value} 不是2的幂",
            )

    return check


def list_of(
    item_rule: Optional[Callable[[Any], None]] = None,
    length: Optional[int] = None,
    min_length: Optional[int] = None,
    max_length: Optional[int] = None,
) -> Callable[[Any], None]:
    """Require a list with optional item validation and length constraints."""
    def check(value: Any) -> None:
        if not isinstance(value, (list, tuple)):
            raise ValidationError(
                f"Expected a list or tuple, got {type(value).__name__}",
                f"期望列表或元组，得到 {type(value).__name__}",
            )
        if length is not None and len(value) != length:
            raise ValidationError(
                f"Expected list of length {length}, got {len(value)}",
                f"期望长度为 {length} 的列表，得到 {len(value)}",
            )
        if min_length is not None and len(value) < min_length:
            raise ValidationError(
                f"Expected list length >= {min_length}, got {len(value)}",
                f"期望列表长度 >= {min_length}，得到 {len(value)}",
            )
        if max_length is not None and len(value) > max_length:
            raise ValidationError(
                f"Expected list length <= {max_length}, got {len(value)}",
                f"期望列表长度 <= {max_length}，得到 {len(value)}",
            )
        if item_rule is not None:
            for i, item in enumerate(value):
                try:
                    item_rule(item)
                except ValidationError as exc:
                    raise ValidationError(
                        f"Invalid item at index {i}: {exc.message_en}",
                        f"索引 {i} 处的项无效: {exc.message_zh or exc.message_en}",
                    ) from exc

    return check


def is_callable() -> Callable[[Any], None]:
    """Require value to be callable."""
    def check(value: Any) -> None:
        if not callable(value):
            raise ValidationError(
                f"Expected a callable, got {type(value).__name__}",
                f"期望可调用对象，得到 {type(value).__name__}",
            )

    return check


def is_profile() -> Callable[[Any], None]:
    """Require value to be a valid Profile (float, int, str, or callable)."""
    def check(value: Any) -> None:
        if isinstance(value, (float, int, str)):
            return
        if callable(value):
            return
        raise ValidationError(
            f"Expected a profile (float, int, str or callable), got {type(value).__name__}",
            f"期望剖面（float, int, str 或可调用对象），得到 {type(value).__name__}",
        )

    return check


def optional(rule: Callable[[Any], None]) -> Callable[[Any], None]:
    """Wrap a rule so that None is allowed."""
    def check(value: Any) -> None:
        if value is not None:
            rule(value)

    return check


# ---------------------------------------------------------------------------
# Smilei-specific cross-parameter validators
# ---------------------------------------------------------------------------

def _get_param(obj: Any, key: str) -> Any:
    """Get parameter from obj attributes or _params dict."""
    val = getattr(obj, key, None)
    if val is None and hasattr(obj, "_params"):
        val = obj._params.get(key, None)
    return val


def validate_cluster_width(obj: Any) -> None:
    """Validate that cluster_width divides the number of cells in a patch along X."""
    cw = _get_param(obj, "cluster_width")
    if cw is None:
        return
    grid_length = _get_param(obj, "grid_length")
    cell_length = _get_param(obj, "cell_length")
    number_of_cells = _get_param(obj, "number_of_cells")
    number_of_patches = _get_param(obj, "number_of_patches")

    if grid_length is not None and cell_length is not None and number_of_patches is not None:
        try:
            nx = int(round(grid_length[0] / cell_length[0]))
            npatch_x = number_of_patches[0]
            cells_per_patch_x = nx // npatch_x
            if cells_per_patch_x % cw != 0:
                raise ValidationError(
                    f"cluster_width ({cw}) must divide the number of cells per patch in X ({cells_per_patch_x}). "
                    f"grid_length[0]={grid_length[0]}, cell_length[0]={cell_length[0]}, number_of_patches[0]={npatch_x}",
                    f"cluster_width ({cw}) 必须整除X方向每个patch的单元格数 ({cells_per_patch_x})。"
                    f"grid_length[0]={grid_length[0]}, cell_length[0]={cell_length[0]}, number_of_patches[0]={npatch_x}",
                )
        except (IndexError, TypeError, ZeroDivisionError):
            pass
    elif number_of_cells is not None and number_of_patches is not None:
        try:
            cells_per_patch_x = number_of_cells[0] // number_of_patches[0]
            if cells_per_patch_x % cw != 0:
                raise ValidationError(
                    f"cluster_width ({cw}) must divide the number of cells per patch in X ({cells_per_patch_x})",
                    f"cluster_width ({cw}) 必须整除X方向每个patch的单元格数 ({cells_per_patch_x})",
                )
        except (IndexError, TypeError, ZeroDivisionError):
            pass


def validate_patches_power_of_2(obj: Any) -> None:
    """Validate that all entries in number_of_patches are powers of 2."""
    patches = _get_param(obj, "number_of_patches")
    if patches is None:
        return
    for i, p in enumerate(patches):
        if not isinstance(p, int) or p <= 0 or (p & (p - 1)):
            raise ValidationError(
                f"number_of_patches[{i}] = {p} is not a positive power of 2",
                f"number_of_patches[{i}] = {p} 不是正2的幂",
            )


def validate_patches_divide_cells(obj: Any) -> None:
    """Validate that number_of_patches evenly divides the number of cells in each dimension."""
    patches = _get_param(obj, "number_of_patches")
    if patches is None:
        return
    grid_length = _get_param(obj, "grid_length")
    cell_length = _get_param(obj, "cell_length")
    number_of_cells = _get_param(obj, "number_of_cells")

    n_cells: list[int] = []
    if number_of_cells is not None:
        n_cells = list(number_of_cells)
    elif grid_length is not None and cell_length is not None:
        try:
            n_cells = [int(round(gl / cl)) for gl, cl in zip(grid_length, cell_length)]
        except (TypeError, ZeroDivisionError):
            return
    else:
        return

    if len(n_cells) != len(patches):
        raise ValidationError(
            f"number_of_cells ({len(n_cells)} dims) and number_of_patches ({len(patches)} dims) must have the same length",
            f"number_of_cells ({len(n_cells)} 维) 和 number_of_patches ({len(patches)} 维) 长度必须相同",
        )

    for i, (nc, npatch) in enumerate(zip(n_cells, patches)):
        if nc % npatch != 0:
            raise ValidationError(
                f"Dimension {i}: number_of_cells ({nc}) is not divisible by number_of_patches ({npatch}). "
                f"Each patch must cover an integer number of cells.",
                f"维度 {i}: number_of_cells ({nc}) 不能被 number_of_patches ({npatch}) 整除。"
                f"每个patch必须覆盖整数个单元格。",
            )


# ---------------------------------------------------------------------------
# Validation decorator
# ---------------------------------------------------------------------------

RuleDict = Dict[str, List[Callable[[Any], None]]]


def validate(
    *,
    rules: Optional[RuleDict] = None,
    cross: Optional[Sequence[Callable[[Any], None]]] = None,
) -> Callable[[type], type]:
    """Class decorator that adds runtime parameter validation to __init__.

    Example::

        @validate(rules={
            "geometry": [is_type(str), one_of("1Dcartesian", "2Dcartesian", ...)],
            "timestep": [is_positive()],
        }, cross=[validate_cluster_width])
        class Main(SmileiBlock):
            ...
    """
    rules = rules or {}
    cross = list(cross or [])

    def decorator(cls: type) -> type:
        original_init = cls.__init__

        def new_init(self, *args, **kwargs):  # type: ignore[no-untyped-def]
            # Validate individual fields
            for key, rule_list in rules.items():
                value = kwargs.get(key, getattr(self, f"_default_{key}", None))
                if value is not None:
                    for rule in rule_list:
                        try:
                            rule(value)
                        except ValidationError as exc:
                            raise ValidationError(
                                f"[{cls.__name__}.{key}] {exc.message_en}",
                                f"[{cls.__name__}.{key}] {exc.message_zh or exc.message_en}",
                            ) from exc
            # Call original init
            original_init(self, *args, **kwargs)
            # Cross-parameter validation
            for validator in cross:
                validator(self)

        cls.__init__ = new_init  # type: ignore[misc]
        return cls

    return decorator
