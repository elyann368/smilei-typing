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


def is_time_selection() -> Callable[[Any], None]:
    """Require a valid Smilei time selection.

    Smilei accepts either one non-negative number or a list with one to five
    entries using ``[period]``, ``[start, period]``,
    ``[start, end, period]``, ``[start, end, period, repeat]`` or
    ``[start, end, period, repeat, spacing]``. The fourth entry (``repeat``)
    must be an integer; the other entries may be integers or floats.
    """

    def fail(message_en: str, message_zh: str) -> None:
        raise ValidationError(message_en, message_zh)

    def check(value: Any) -> None:
        if isinstance(value, bool):
            fail(
                "Expected a number or a time-selection list, got bool",
                "期望数值或时间选择列表，得到 bool",
            )

        if isinstance(value, (int, float)):
            if not math.isfinite(float(value)) or value < 0:
                fail(
                    f"Time selection must be a finite value >= 0, got {value!r}",
                    f"时间选择必须是 >= 0 的有限数值，得到 {value!r}",
                )
            return

        if not isinstance(value, (list, tuple)):
            fail(
                f"Expected a number or a time-selection list, got {type(value).__name__}",
                f"期望数值或时间选择列表，得到 {type(value).__name__}",
            )

        if not 1 <= len(value) <= 5:
            fail(
                f"Time-selection list length must be between 1 and 5, got {len(value)}",
                f"时间选择列表长度必须为 1 到 5，得到 {len(value)}",
            )

        for index, item in enumerate(value):
            if isinstance(item, bool) or not isinstance(item, (int, float)):
                fail(
                    f"Time-selection item {index} must be a number, got {type(item).__name__}",
                    f"时间选择第 {index} 项必须是数值，得到 {type(item).__name__}",
                )
            if not math.isfinite(float(item)) or item < 0:
                fail(
                    f"Time-selection item {index} must be finite and >= 0, got {item!r}",
                    f"时间选择第 {index} 项必须是 >= 0 的有限数值，得到 {item!r}",
                )

        if len(value) >= 4 and (isinstance(value[3], bool) or not isinstance(value[3], int)):
            fail(
                f"Time-selection repeat (item 3) must be an integer, got {value[3]!r}",
                f"时间选择 repeat（第 3 项）必须是整数，得到 {value[3]!r}",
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


def compute_number_of_cells(obj: Any) -> Optional[List[int]]:
    """Return the number of cells in each configured dimension, if available."""
    number_of_cells = _get_param(obj, "number_of_cells")
    if number_of_cells is not None:
        try:
            return [int(v) for v in number_of_cells]
        except (TypeError, ValueError):
            return None

    grid_length = _get_param(obj, "grid_length")
    cell_length = _get_param(obj, "cell_length")
    if grid_length is None or cell_length is None:
        return None

    try:
        return [int(round(float(gl) / float(cl))) for gl, cl in zip(grid_length, cell_length)]
    except (TypeError, ValueError, ZeroDivisionError):
        return None


def compute_cfl_limit(cell_length: Sequence[Union[int, float]]) -> float:
    """Return the normalized explicit EM CFL timestep for Cartesian grids."""
    inverse_squared_sum = 0.0
    for dx in cell_length:
        dx_float = float(dx)
        if dx_float <= 0.0:
            raise ValidationError(
                f"cell_length entries must be > 0, got {dx_float}",
                f"cell_length 中的值必须 > 0，得到 {dx_float}",
            )
        inverse_squared_sum += 1.0 / (dx_float * dx_float)
    if inverse_squared_sum <= 0.0:
        raise ValidationError(
            "Cannot compute CFL limit without at least one cell length",
            "至少需要一个 cell_length 才能计算 CFL 限制",
        )
    return 1.0 / math.sqrt(inverse_squared_sum)


def validate_cluster_width(obj: Any) -> None:
    """Validate that cluster_width divides the number of cells in a patch along X."""
    cw = _get_param(obj, "cluster_width")
    if cw is None:
        return
    number_of_patches = _get_param(obj, "number_of_patches")
    number_of_cells = compute_number_of_cells(obj)
    if number_of_cells is None or number_of_patches is None:
        return

    try:
        cells_per_patch_x = number_of_cells[0] // number_of_patches[0]
        if cells_per_patch_x % cw != 0:
            raise ValidationError(
                f"cluster_width ({cw}) must divide the number of cells per patch in X ({cells_per_patch_x}). "
                f"number_of_cells[0]={number_of_cells[0]}, number_of_patches[0]={number_of_patches[0]}",
                f"cluster_width ({cw}) 必须整除X方向每个patch的单元格数 ({cells_per_patch_x})。"
                f"number_of_cells[0]={number_of_cells[0]}, number_of_patches[0]={number_of_patches[0]}",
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
    n_cells = compute_number_of_cells(obj)
    if n_cells is None:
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


def validate_cfl_condition(obj: Any) -> None:
    """Validate that Main.timestep is not above the Cartesian CFL limit."""
    cell_length = _get_param(obj, "cell_length")
    timestep = _get_param(obj, "timestep")
    timestep_over_cfl = _get_param(obj, "timestep_over_CFL")

    if timestep_over_cfl is not None and float(timestep_over_cfl) > 1.0:
        raise ValidationError(
            f"timestep_over_CFL ({timestep_over_cfl}) must be <= 1.0 for an explicit EM CFL condition",
            f"timestep_over_CFL ({timestep_over_cfl}) 必须 <= 1.0，才满足显式电磁场 CFL 条件",
        )

    if cell_length is None or timestep is None:
        return

    try:
        cfl_limit = compute_cfl_limit(cell_length)
        timestep_float = float(timestep)
    except (TypeError, ValueError):
        return

    tolerance = 1e-12
    if timestep_float > cfl_limit * (1.0 + tolerance):
        ratio = timestep_float / cfl_limit
        raise ValidationError(
            f"timestep ({timestep_float:.12g}) exceeds the CFL limit ({cfl_limit:.12g}); "
            f"timestep/CFL={ratio:.6g}, cell_length={list(cell_length)}",
            f"timestep ({timestep_float:.12g}) 超过 CFL 限制 ({cfl_limit:.12g})；"
            f"timestep/CFL={ratio:.6g}, cell_length={list(cell_length)}",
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
                            error = ValidationError(
                                f"[{cls.__name__}.{key}] {exc.message_en}",
                                f"[{cls.__name__}.{key}] {exc.message_zh or exc.message_en}",
                            )
                            _record_validation_error(error)
                            raise error from exc
            # Call original init
            original_init(self, *args, **kwargs)
            # Cross-parameter validation
            for validator in cross:
                try:
                    validator(self)
                except ValidationError as exc:
                    from .registry import unregister_block

                    unregister_block(self)
                    _record_validation_error(exc)
                    raise

        cls.__init__ = new_init  # type: ignore[misc]
        return cls

    return decorator


def _record_validation_error(error: ValidationError) -> None:
    from .registry import record_validation_error

    record_validation_error(error)
