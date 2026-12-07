"""Data models shared by the integration engine, the problems and the UI.

The models are plain, immutable dataclasses so that results produced by the
engine can be safely passed around between the GUI, the graph engine and the
PDF exporter without any of them being able to modify the mathematics.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

import sympy as sp


class MathEngineError(RuntimeError):
    """Raised when a calculation cannot be completed or fails validation."""


@dataclass(frozen=True)
class Region:
    """One sub-interval of an area calculation.

    For an *area under a curve* problem the integrand is ``f(x)`` and ``sign``
    tells whether the curve lies above (+1) or below (-1) the x-axis.
    For an *area between curves* problem the integrand is ``upper - lower``.
    """

    index: int
    left: sp.Expr
    right: sp.Expr
    test_point: sp.Expr
    test_value: sp.Expr
    sign: int
    integrand: sp.Expr
    antiderivative: sp.Expr
    integral: sp.Expr  # signed value of the definite integral of the integrand
    upper: Optional[sp.Expr] = None
    lower: Optional[sp.Expr] = None

    @property
    def area(self) -> sp.Expr:
        return sp.Abs(self.integral)


@dataclass(frozen=True)
class CurveAreaResult:
    """Area enclosed between a curve ``y = f(x)`` and the x-axis on [a, b]."""

    function: sp.Expr
    a: sp.Expr
    b: sp.Expr
    roots: tuple  # every root of f inside [a, b] (sorted)
    regions: tuple  # tuple[Region, ...]
    antiderivative: sp.Expr
    net_integral: sp.Expr
    total_area: sp.Expr
    numeric_area: float
    verified: bool

    @property
    def absolute_error(self) -> float:
        return abs(float(self.total_area) - self.numeric_area)


@dataclass(frozen=True)
class BetweenAreaResult:
    """Area enclosed between two curves ``y = f(x)`` and ``y = g(x)``."""

    f: sp.Expr
    g: sp.Expr
    a: sp.Expr
    b: sp.Expr
    intersections: tuple  # tuple[(x, y), ...]
    regions: tuple  # tuple[Region, ...]
    total_area: sp.Expr
    numeric_area: float
    verified: bool

    @property
    def absolute_error(self) -> float:
        return abs(float(self.total_area) - self.numeric_area)


@dataclass(frozen=True)
class Step:
    """One step of a written solution: Arabic explanation + LaTeX formulas."""

    title: str
    text: str
    formulas: tuple = field(default_factory=tuple)
    kind: str = "normal"  # "normal" | "result" | "note" | "check"


@dataclass(frozen=True)
class Solution:
    """Full worked solution of a problem."""

    problem_number: int
    steps: tuple  # tuple[Step, ...]
    total_area: sp.Expr
    area_latex: str
    numeric_area: float
    verified: bool
    result: object  # CurveAreaResult | BetweenAreaResult

    @property
    def area_float(self) -> float:
        return float(self.total_area)
