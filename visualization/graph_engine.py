"""Draws coordinate graphs, curves and shaded areas with Matplotlib.

The graph engine is independent from Qt: it draws on any Matplotlib
``Figure`` – the interactive canvas inside the application, or an off-screen
figure used when exporting a PDF.  Artists are tagged with a *gid* so the GUI
can animate them:

* ``"curve"``  – function curves (drawn progressively from left to right)
* ``"region"`` – shaded areas (faded in)
* ``"label"``  – points, boundaries and annotations (faded in last)
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

import numpy as np
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter

from mathematics.latex_format import tex
from mathematics.models import BetweenAreaResult, CurveAreaResult
from resources.styles.theme import Colors


@dataclass(frozen=True)
class GraphTheme:
    figure_bg: str
    axes_bg: str
    grid: str
    axis: str
    text: str
    muted: str
    curve: str
    curve_alt: str
    positive: str
    negative: str
    between: str
    boundary: str
    point: str
    box_bg: str

    @staticmethod
    def dark() -> "GraphTheme":
        return GraphTheme(
            figure_bg="#0E1430", axes_bg="#0E1430", grid="#1E2752", axis="#AAB3DB",
            text=Colors.TEXT, muted=Colors.TEXT_MUTED, curve=Colors.ACCENT,
            curve_alt=Colors.PINK, positive=Colors.ACCENT, negative=Colors.PRIMARY,
            between=Colors.PRIMARY, boundary=Colors.WARNING, point="#FFFFFF", box_bg="#161E46",
        )

    @staticmethod
    def light() -> "GraphTheme":
        return GraphTheme(
            figure_bg="#FFFFFF", axes_bg="#FFFFFF", grid="#E3E6F2", axis="#2B3150",
            text="#141A33", muted="#5A6285", curve="#0891B2", curve_alt="#DB2777",
            positive="#06B6D4", negative="#7C3AED", between="#7C3AED", boundary="#D97706",
            point="#141A33", box_bg="#F3F0FF",
        )


@dataclass
class GraphInfo:
    """What the GUI needs to know about a rendered graph."""

    ax: object
    home_xlim: tuple
    home_ylim: tuple
    curves: list = field(default_factory=list)  # [(latex name, numpy function, colour)]


class GraphEngine:
    """High-level drawing API used for the three problems."""

    SAMPLES = 1400

    def __init__(self, figure: Figure, theme: GraphTheme | None = None) -> None:
        self.figure = figure
        self.theme = theme or GraphTheme.dark()

    # ------------------------------------------------------------- general
    def new_axes(self):
        self.figure.clear()
        self.figure.set_facecolor(self.theme.figure_bg)
        ax = self.figure.add_subplot(111)
        self.figure.subplots_adjust(left=0.06, right=0.97, top=0.95, bottom=0.07)
        self._style_axes(ax)
        return ax

    def _style_axes(self, ax) -> None:
        t = self.theme
        ax.set_facecolor(t.axes_bg)
        ax.grid(True, color=t.grid, linewidth=0.8, alpha=0.9)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_position("zero")
            ax.spines[side].set_color(t.axis)
            ax.spines[side].set_linewidth(1.3)
            ax.spines[side].set_zorder(3)
        ax.tick_params(colors=t.muted, labelsize=9, length=4)
        # The origin is already labelled on the x-axis: hide the duplicate "0" on the y-axis
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: "" if abs(v) < 1e-12 else f"{v:g}"))
        # Arrow heads at the positive ends of both axes (coordinate-plane look)
        ax.plot(1, 0, ">", color=t.axis, markersize=7, transform=ax.get_yaxis_transform(), clip_on=False)
        ax.plot(0, 1, "^", color=t.axis, markersize=7, transform=ax.get_xaxis_transform(), clip_on=False)
        ax.annotate("$x$", xy=(1, 0), xycoords=ax.get_yaxis_transform(), xytext=(-4, 8),
                    textcoords="offset points", color=t.text, fontsize=13, ha="right")
        ax.annotate("$y$", xy=(0, 1), xycoords=ax.get_xaxis_transform(), xytext=(10, -10),
                    textcoords="offset points", color=t.text, fontsize=13, va="top")

    def _apply_ranges(self, ax, options: dict) -> None:
        if "x_range" in options:
            ax.set_xlim(*options["x_range"])
        if "y_range" in options:
            ax.set_ylim(*options["y_range"])
        if options.get("pi_ticks"):
            ticks = [-np.pi / 2, 0, np.pi / 2, np.pi]
            labels = [r"$-\frac{\pi}{2}$", "$0$", r"$\frac{\pi}{2}$", r"$\pi$"]
            lo, hi = ax.get_xlim()
            pairs = [(t, l) for t, l in zip(ticks, labels) if lo <= t <= hi]
            ax.set_xticks([p[0] for p in pairs], [p[1] for p in pairs])
            ax.tick_params(axis="x", labelsize=12)

    def _legend(self, ax) -> None:
        t = self.theme
        legend = ax.legend(loc="upper right", fontsize=10, facecolor=t.box_bg, edgecolor=t.grid,
                           labelcolor=t.text, framealpha=0.92, borderpad=0.7)
        legend.set_zorder(10)

    def _area_box(self, ax, latex: str) -> None:
        t = self.theme
        ax.text(0.02, 0.97, f"${latex}$", transform=ax.transAxes, fontsize=15, color=t.text,
                va="top", ha="left", gid="label", zorder=10,
                bbox=dict(boxstyle="round,pad=0.5", facecolor=t.box_bg, edgecolor=t.curve, linewidth=1.2))

    def _point(self, ax, x, y, text: str, offset=(8, 10)) -> None:
        t = self.theme
        ax.scatter([float(x)], [float(y)], s=55, color=t.axes_bg, edgecolors=t.point,
                   linewidths=2, zorder=8, gid="label")
        ax.annotate(f"${text}$", xy=(float(x), float(y)), xytext=offset, textcoords="offset points",
                    color=t.text, fontsize=11, zorder=9, gid="label",
                    bbox=dict(boxstyle="round,pad=0.25", facecolor=t.box_bg, edgecolor="none", alpha=0.85))

    @staticmethod
    def _sample(a: float, b: float, n: int) -> np.ndarray:
        return np.linspace(float(a), float(b), n)

    # --------------------------------------------------------- dispatching
    def render(self, problem, solution) -> GraphInfo:
        result = solution.result
        if isinstance(result, CurveAreaResult):
            return self.plot_area_under_curve(result, problem.graph_options, problem.engine.to_numpy)
        if isinstance(result, BetweenAreaResult):
            return self.plot_area_between(result, problem.graph_options, problem.engine.to_numpy)
        raise TypeError(f"Unsupported result type: {type(result).__name__}")

    # ------------------------------------------------- area under a curve
    def plot_area_under_curve(self, result: CurveAreaResult, options: dict,
                              to_numpy: Callable) -> GraphInfo:
        t = self.theme
        ax = self.new_axes()
        fn = to_numpy(result.function)
        x_lo, x_hi = options.get("x_range", (float(result.a) - 1, float(result.b) + 1))

        xs = self._sample(x_lo, x_hi, self.SAMPLES)
        ax.plot(xs, fn(xs), color=t.curve, linewidth=2.6, zorder=5, gid="curve",
                label=f"$f(x) = {tex(result.function)}$")

        labelled = set()
        for region in result.regions:
            xr = self._sample(region.left, region.right, 500)
            yr = fn(xr)
            positive = region.sign > 0
            color = t.positive if positive else t.negative
            label = None
            if region.sign not in labelled:
                label = r"$f(x) > 0$  (above the x-axis)" if positive else r"$f(x) < 0$  (below the x-axis)"
                labelled.add(region.sign)
            ax.fill_between(xr, yr, 0, color=color, alpha=0.38, linewidth=0, zorder=2,
                            gid="region", label=label)
            mid = (float(region.left) + float(region.right)) / 2
            name = f"A_{{{region.index}}}" if len(result.regions) > 1 else "A"
            ax.text(mid, float(fn(np.array([mid]))[0]) / 2, f"${name} = {tex(region.area)}$",
                    ha="center", va="center", fontsize=13, color=t.text, zorder=9, gid="label",
                    bbox=dict(boxstyle="round,pad=0.3", facecolor=t.box_bg, edgecolor=color, alpha=0.9))

        a, b = float(result.a), float(result.b)
        for i, limit in enumerate((a, b)):
            ax.axvline(limit, color=t.boundary, linestyle="--", linewidth=1.5, zorder=4, gid="label",
                       label=(rf"$x = {tex(result.a)},\ x = {tex(result.b)}$  (limits)" if i == 0 else None))

        for root in result.roots:
            offset = (8, 10) if float(root) < (a + b) / 2 else (-34, 10)
            self._point(ax, root, 0, rf"({tex(root)},\,0)", offset=offset)

        self._area_box(ax, f"A = {tex(result.total_area)}")
        self._apply_ranges(ax, options)
        self._legend(ax)
        return GraphInfo(ax=ax, home_xlim=ax.get_xlim(), home_ylim=ax.get_ylim(),
                         curves=[("f(x)", fn, t.curve)])

    # -------------------------------------------------- area between curves
    def plot_area_between(self, result: BetweenAreaResult, options: dict,
                          to_numpy: Callable) -> GraphInfo:
        t = self.theme
        ax = self.new_axes()
        f, g = to_numpy(result.f), to_numpy(result.g)
        x_lo, x_hi = options.get("x_range", (float(result.a) - 1, float(result.b) + 1))
        xs = self._sample(x_lo, x_hi, self.SAMPLES)

        ax.plot(xs, f(xs), color=t.curve, linewidth=2.6, zorder=5, gid="curve",
                label=f"$f(x) = {tex(result.f)}$")
        ax.plot(xs, g(xs), color=t.curve_alt, linewidth=2.6, zorder=5, gid="curve",
                label=f"$g(x) = {tex(result.g)}$")

        for region in result.regions:
            xr = self._sample(region.left, region.right, 500)
            upper, lower = to_numpy(region.upper), to_numpy(region.lower)
            ax.fill_between(xr, lower(xr), upper(xr), color=t.between, alpha=0.42, linewidth=0,
                            zorder=2, gid="region",
                            label=(r"enclosed area" if region.index == 1 else None))
            mid = (float(region.left) + float(region.right)) / 2
            y_mid = (float(upper(np.array([mid]))[0]) + float(lower(np.array([mid]))[0])) / 2
            ax.text(mid, y_mid, f"$A = {tex(region.integral)}$", ha="center", va="center",
                    fontsize=13, color=t.text, zorder=9, gid="label",
                    bbox=dict(boxstyle="round,pad=0.3", facecolor=t.box_bg, edgecolor=t.between, alpha=0.9))

        for i, (px, py) in enumerate(result.intersections):
            ax.plot([float(px), float(px)], [0, float(py)], color=t.boundary, linestyle="--",
                    linewidth=1.4, zorder=4, gid="label",
                    label=("intersection points" if i == 0 else None))
            offset = (-62, 6) if i == 0 else (10, -18)
            self._point(ax, px, py, rf"({tex(px)},\,{tex(py)})", offset=offset)

        self._area_box(ax, f"A = {tex(result.total_area)}")
        self._apply_ranges(ax, options)
        self._legend(ax)
        return GraphInfo(ax=ax, home_xlim=ax.get_xlim(), home_ylim=ax.get_ylim(),
                         curves=[("f(x)", f, t.curve), ("g(x)", g, t.curve_alt)])
