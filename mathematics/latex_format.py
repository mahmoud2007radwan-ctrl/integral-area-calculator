"""Helpers that turn SymPy objects into LaTeX understood by Matplotlib mathtext.

Matplotlib's mathtext supports a large subset of LaTeX, but not everything
SymPy can emit (for example ``\\limits``).  All LaTeX shown in the
application is produced here so the formatting rules live in one place.
"""
from __future__ import annotations

import sympy as sp


def tex(expr) -> str:
    """LaTeX for an expression, e.g. ``x^{3} - 4 x`` or ``2 \\sin {x}``."""
    return sp.latex(sp.sympify(expr), fold_func_brackets=True)


def tex_value(value) -> str:
    """LaTeX for a numeric value (keeps exact fractions and multiples of pi)."""
    return tex(sp.nsimplify(value) if isinstance(value, float) else value)


def tex_paren(expr) -> str:
    """Wrap an expression in parentheses when it is a sum/negative number."""
    expr = sp.sympify(expr)
    body = tex(expr)
    if expr.is_Add or (expr.is_number and expr.is_negative):
        return rf"\left({body}\right)"
    return body


def tex_interval(a, b) -> str:
    return rf"\left[{tex(a)},\, {tex(b)}\right]"


def tex_integral(integrand, a, b, symbol: str = "x") -> str:
    """``\\int_a^b (integrand) dx``."""
    integrand = sp.sympify(integrand)
    body = tex(integrand)
    if integrand.is_Add:
        body = rf"\left({body}\right)"
    return rf"\int_{{{tex(a)}}}^{{{tex(b)}}} {body}\,d{symbol}"


def tex_substitution(expr, symbol: sp.Symbol, value) -> str:
    """Show ``expr`` with ``symbol`` replaced by ``value`` *without* evaluating.

    The value is injected as a placeholder symbol so that SymPy keeps the
    original term order, e.g. ``F(x) = x^4/4 - 2x^2`` at ``x = -2`` becomes
    ``\\frac{(-2)^{4}}{4} - 2 \\cdot (-2)^{2}``.
    """
    value = sp.sympify(value)
    shown = tex(value)
    simple = value.is_Integer or isinstance(value, sp.NumberSymbol)
    if value.is_number and (value.is_negative or not simple):
        shown = rf"\left({shown}\right)"
    placeholder = sp.Symbol(shown, real=True)
    return sp.latex(expr.subs(symbol, placeholder), fold_func_brackets=True, mul_symbol="dot")


def tex_point(x_value, y_value) -> str:
    return rf"\left({tex(x_value)},\, {tex(y_value)}\right)"


def tex_list(values) -> str:
    return r",\quad ".join(f"x = {tex(v)}" for v in values)


def decimal(value, digits: int = 4) -> str:
    """Plain decimal string of an exact value (e.g. ``1.3333``)."""
    number = float(value)
    text = f"{number:.{digits}f}".rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text
