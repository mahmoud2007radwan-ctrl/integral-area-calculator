"""Symbolic integration engine (SymPy) with independent numerical validation (NumPy).

Every result returned by this engine is:

1. computed *symbolically* (exact roots, exact antiderivatives, exact areas),
2. cross-checked symbolically (Fundamental Theorem of Calculus vs. SymPy's
   direct definite integral), and
3. validated *numerically* with a composite Simpson rule on |f| or |f - g|.

Nothing in here is hard-coded for a particular problem.
"""
from __future__ import annotations

from typing import Callable, Optional, Sequence

import numpy as np
import sympy as sp

from .models import BetweenAreaResult, CurveAreaResult, MathEngineError, Region

X = sp.Symbol("x", real=True)


class IntegrationEngine:
    """Computes roots, intersections, definite integrals and enclosed areas."""

    RELATIVE_TOLERANCE = 1e-6

    def __init__(self, symbol: sp.Symbol = X, samples: int = 200_000) -> None:
        if samples % 2:
            samples += 1  # Simpson's rule needs an even number of panels
        self.x = symbol
        self.samples = samples

    # ------------------------------------------------------------------ basics
    def antiderivative(self, expr: sp.Expr) -> sp.Expr:
        """Indefinite integral F(x) (the constant C is omitted)."""
        result = sp.integrate(sp.expand(expr), self.x)
        if result.has(sp.Integral):
            raise MathEngineError(f"Could not find an antiderivative of {expr}")
        return result

    def evaluate(self, expr: sp.Expr, value) -> sp.Expr:
        return sp.nsimplify(sp.simplify(expr.subs(self.x, value)))

    def definite_integral(self, expr: sp.Expr, a, b) -> sp.Expr:
        """Exact value of the definite integral, validated two independent ways."""
        F = self.antiderivative(expr)
        ftc_value = sp.simplify(self.evaluate(F, b) - self.evaluate(F, a))
        direct_value = sp.simplify(sp.integrate(expr, (self.x, a, b)))
        if sp.simplify(ftc_value - direct_value) != 0:
            raise MathEngineError(
                f"Inconsistent integral of {expr} on [{a}, {b}]: {ftc_value} vs {direct_value}"
            )
        return ftc_value

    def sign_at(self, expr: sp.Expr, point) -> int:
        value = self.evaluate(expr, point)
        if value.is_zero:
            return 0
        if value.is_positive:
            return 1
        if value.is_negative:
            return -1
        numeric = float(value)
        return 0 if abs(numeric) < 1e-12 else (1 if numeric > 0 else -1)

    def roots_in_interval(self, expr: sp.Expr, a, b) -> list:
        """Exact real roots of ``expr = 0`` inside the closed interval [a, b]."""
        solutions = sp.solveset(sp.Eq(expr, 0), self.x, domain=sp.Interval(a, b))
        if solutions is sp.S.EmptySet:
            return []
        if not isinstance(solutions, sp.FiniteSet):
            raise MathEngineError(f"Could not isolate the roots of {expr} on [{a}, {b}]")
        roots = sorted(solutions, key=lambda r: float(r))
        for root in roots:  # validation: every root really is a zero
            if not sp.simplify(expr.subs(self.x, root)) == 0:
                raise MathEngineError(f"Root validation failed for x = {root}")
        return roots

    def intersections(self, f: sp.Expr, g: sp.Expr, domain=sp.S.Reals) -> list:
        """Exact intersection points ``(x, y)`` of ``y = f(x)`` and ``y = g(x)``."""
        solutions = sp.solveset(sp.Eq(f, g), self.x, domain=domain)
        if not isinstance(solutions, sp.FiniteSet):
            raise MathEngineError("The curves do not intersect in a finite set of points")
        points = []
        for xi in sorted(solutions, key=lambda r: float(r)):
            y_f, y_g = self.evaluate(f, xi), self.evaluate(g, xi)
            if sp.simplify(y_f - y_g) != 0:
                raise MathEngineError(f"Intersection validation failed at x = {xi}")
            points.append((xi, y_f))
        return points

    @staticmethod
    def partition(a, b, cut_points: Sequence) -> list:
        """Sorted unique partition points of [a, b] including the cut points."""
        inside = [p for p in cut_points if float(a) <= float(p) <= float(b)]
        return sorted(sp.FiniteSet(a, b, *inside), key=lambda p: float(p))

    # --------------------------------------------------------------- numerics
    def to_numpy(self, expr: sp.Expr) -> Callable[[np.ndarray], np.ndarray]:
        """Vectorised NumPy function of an expression (constants are broadcast)."""
        fn = sp.lambdify(self.x, expr, modules="numpy")

        def wrapped(values):
            values = np.asarray(values, dtype=float)
            return np.broadcast_to(np.asarray(fn(values), dtype=float), values.shape).copy()

        return wrapped

    def numeric_integral(self, expr: sp.Expr, a, b, absolute: bool = False) -> float:
        """Composite Simpson rule – an independent check of the exact result."""
        lo, hi = float(a), float(b)
        xs = np.linspace(lo, hi, self.samples + 1)
        ys = self.to_numpy(expr)(xs)
        if absolute:
            ys = np.abs(ys)
        h = (hi - lo) / self.samples
        return float(h / 3.0 * (ys[0] + ys[-1] + 4.0 * ys[1:-1:2].sum() + 2.0 * ys[2:-1:2].sum()))

    def is_verified(self, exact: sp.Expr, numeric: float) -> bool:
        exact_value = float(exact)
        return abs(exact_value - numeric) <= self.RELATIVE_TOLERANCE * max(1.0, abs(exact_value))

    # ----------------------------------------------------------- area problems
    def area_under_curve(self, f: sp.Expr, a, b) -> CurveAreaResult:
        """Area between ``y = f(x)`` and the x-axis on [a, b].

        The interval is split at every root of f; on each piece the sign of f
        is constant, so the area is the sum of the absolute values of the
        integrals over the pieces.
        """
        a, b = sp.sympify(a), sp.sympify(b)
        if not float(a) < float(b):
            raise MathEngineError("The lower limit must be smaller than the upper limit")
        roots = self.roots_in_interval(f, a, b)
        points = self.partition(a, b, roots)
        F = self.antiderivative(f)

        regions = []
        for index, (left, right) in enumerate(zip(points[:-1], points[1:]), start=1):
            mid = sp.nsimplify((left + right) / 2)
            sign = self.sign_at(f, mid)
            regions.append(
                Region(
                    index=index,
                    left=left,
                    right=right,
                    test_point=mid,
                    test_value=self.evaluate(f, mid),
                    sign=sign,
                    integrand=f,
                    antiderivative=F,
                    integral=self.definite_integral(f, left, right),
                )
            )

        total = sp.nsimplify(sp.simplify(sum((sp.Abs(r.integral) for r in regions), sp.S.Zero)))
        net = self.definite_integral(f, a, b)
        numeric = self.numeric_integral(f, a, b, absolute=True)
        return CurveAreaResult(
            function=f,
            a=a,
            b=b,
            roots=tuple(roots),
            regions=tuple(regions),
            antiderivative=F,
            net_integral=net,
            total_area=total,
            numeric_area=numeric,
            verified=self.is_verified(total, numeric),
        )

    def area_between(self, f: sp.Expr, g: sp.Expr, a=None, b=None) -> BetweenAreaResult:
        """Area enclosed between ``y = f(x)`` and ``y = g(x)``.

        If no limits are given, the enclosed region between the first and the
        last intersection point is used.  On each sub-interval the upper curve
        is detected automatically from a test point.
        """
        points = self.intersections(f, g)
        if a is None or b is None:
            if len(points) < 2:
                raise MathEngineError("The curves must intersect at least twice to enclose an area")
            a, b = points[0][0], points[-1][0]
        a, b = sp.sympify(a), sp.sympify(b)
        cuts = self.partition(a, b, [p[0] for p in points])

        regions = []
        for index, (left, right) in enumerate(zip(cuts[:-1], cuts[1:]), start=1):
            mid = sp.nsimplify((left + right) / 2)
            sign = self.sign_at(f - g, mid)
            upper, lower = (f, g) if sign >= 0 else (g, f)
            integrand = sp.expand(upper - lower)
            regions.append(
                Region(
                    index=index,
                    left=left,
                    right=right,
                    test_point=mid,
                    test_value=self.evaluate(f - g, mid),
                    sign=sign,
                    integrand=integrand,
                    antiderivative=self.antiderivative(integrand),
                    integral=self.definite_integral(integrand, left, right),
                    upper=upper,
                    lower=lower,
                )
            )

        total = sp.nsimplify(sp.simplify(sum((r.integral for r in regions), sp.S.Zero)))
        numeric = self.numeric_integral(f - g, a, b, absolute=True)
        return BetweenAreaResult(
            f=f,
            g=g,
            a=a,
            b=b,
            intersections=tuple(points),
            regions=tuple(regions),
            total_area=total,
            numeric_area=numeric,
            verified=self.is_verified(total, numeric),
        )


_default_engine: Optional[IntegrationEngine] = None


def default_engine() -> IntegrationEngine:
    """Shared engine instance (creating it is cheap, but one is enough)."""
    global _default_engine
    if _default_engine is None:
        _default_engine = IntegrationEngine()
    return _default_engine
