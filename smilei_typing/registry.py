"""Runtime registry for namelist blocks created by helper scripts."""
from __future__ import annotations

from typing import Any, List, Optional, Union

_BLOCKS: List[Any] = []
_VALIDATION_ERRORS: List[Any] = []


def register_block(block: Any) -> None:
    """Remember a block instance in creation order."""
    _BLOCKS.append(block)


def unregister_block(block: Any) -> None:
    """Forget a partially constructed block after cross-validation fails."""
    for index in range(len(_BLOCKS) - 1, -1, -1):
        if _BLOCKS[index] is block:
            del _BLOCKS[index]
            return


def clear_registry() -> None:
    """Clear all remembered block instances."""
    _BLOCKS.clear()


def get_blocks(kind: Optional[Union[str, type]] = None) -> List[Any]:
    """Return remembered blocks, optionally filtered by class name or class."""
    if kind is None:
        return list(_BLOCKS)
    if isinstance(kind, str):
        return [block for block in _BLOCKS if block.__class__.__name__ == kind]
    return [block for block in _BLOCKS if isinstance(block, kind)]


def latest_block(kind: Union[str, type]) -> Optional[Any]:
    """Return the most recently created block matching class name or class."""
    for block in reversed(_BLOCKS):
        if isinstance(kind, str):
            if block.__class__.__name__ == kind:
                return block
        elif isinstance(block, kind):
            return block
    return None


def record_validation_error(error: Any) -> None:
    """Remember a validation error raised while loading a namelist."""
    _VALIDATION_ERRORS.append(error)


def clear_validation_errors() -> None:
    """Clear remembered validation errors."""
    _VALIDATION_ERRORS.clear()


def get_validation_errors() -> List[Any]:
    """Return remembered validation errors."""
    return list(_VALIDATION_ERRORS)
