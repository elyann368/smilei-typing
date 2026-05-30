"""Pre-defined spatial and temporal profiles for Smilei namelists.

These functions are actually implemented in the Smilei C++ backend.
This module provides typed stubs for Pylance autocompletion and runtime hints.
"""
from __future__ import annotations

from typing import Any, Callable, Optional, Sequence, Union

# The real Smilei backend returns a callable profile object.
# We type it as Callable[..., Any] for namelist usage.
_ProfileCallable = Callable[..., Any]


def constant(
    value: float,
    xvacuum: float = 0.0,
    yvacuum: float = 0.0,
) -> _ProfileCallable:
    """Constant spatial profile."""
    return lambda *args, **kwargs: None


def trapezoidal(
    max: float,
    xvacuum: float = 0.0,
    xplateau: Optional[float] = None,
    xslope1: float = 0.0,
    xslope2: float = 0.0,
    yvacuum: float = 0.0,
    yplateau: Optional[float] = None,
    yslope1: float = 0.0,
    yslope2: float = 0.0,
) -> _ProfileCallable:
    """Trapezoidal spatial profile."""
    return lambda *args, **kwargs: None


def gaussian(
    max: float,
    xvacuum: float = 0.0,
    xlength: Optional[float] = None,
    xfwhm: Optional[float] = None,
    xcenter: Optional[float] = None,
    xorder: float = 2.0,
    yvacuum: float = 0.0,
    ylength: Optional[float] = None,
    yfwhm: Optional[float] = None,
    ycenter: Optional[float] = None,
    yorder: float = 2.0,
) -> _ProfileCallable:
    """Gaussian spatial profile."""
    return lambda *args, **kwargs: None


def polygonal(
    xpoints: Sequence[float] = (),
    xvalues: Sequence[float] = (),
) -> _ProfileCallable:
    """Polygonal spatial profile."""
    return lambda *args, **kwargs: None


def cosine(
    base: float,
    amplitude: float = 1.0,
    xvacuum: float = 0.0,
    xlength: Optional[float] = None,
    xphi: float = 0.0,
    xnumber: float = 1.0,
) -> _ProfileCallable:
    """Cosine spatial profile."""
    return lambda *args, **kwargs: None


def polynomial(
    x0: float = 0.0,
    y0: float = 0.0,
    z0: float = 0.0,
    **orders: Sequence[float],
) -> _ProfileCallable:
    """Polynomial spatial profile."""
    return lambda *args, **kwargs: None


# ---------------------------------------------------------------------------
# Pre-defined temporal profiles
# ---------------------------------------------------------------------------


def tconstant(
    start: float = 0.0,
) -> _ProfileCallable:
    """Constant temporal profile."""
    return lambda *args, **kwargs: None


def ttrapezoidal(
    start: float = 0.0,
    plateau: Optional[float] = None,
    slope1: float = 0.0,
    slope2: float = 0.0,
) -> _ProfileCallable:
    """Trapezoidal temporal profile."""
    return lambda *args, **kwargs: None


def tgaussian(
    start: float = 0.0,
    duration: Optional[float] = None,
    fwhm: Optional[float] = None,
    center: Optional[float] = None,
    order: float = 2.0,
) -> _ProfileCallable:
    """Gaussian temporal profile."""
    return lambda *args, **kwargs: None


def tpolygonal(
    points: Sequence[float] = (),
    values: Sequence[float] = (),
) -> _ProfileCallable:
    """Polygonal temporal profile."""
    return lambda *args, **kwargs: None


def tcosine(
    base: float = 0.0,
    amplitude: float = 1.0,
    start: float = 0.0,
    duration: Optional[float] = None,
    phi: float = 0.0,
    freq: float = 1.0,
) -> _ProfileCallable:
    """Cosine temporal profile."""
    return lambda *args, **kwargs: None


def tpolynomial(
    t0: float = 0.0,
    **orders: Sequence[float],
) -> _ProfileCallable:
    """Polynomial temporal profile."""
    return lambda *args, **kwargs: None


def tsin2plateau(
    start: float = 0.0,
    fwhm: float = 0.0,
    plateau: Optional[float] = None,
    slope1: Optional[float] = None,
    slope2: Optional[float] = None,
) -> _ProfileCallable:
    """sin² plateau temporal profile."""
    return lambda *args, **kwargs: None
