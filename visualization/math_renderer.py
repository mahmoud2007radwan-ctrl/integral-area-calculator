"""Renders LaTeX formulas to transparent PNG images with Matplotlib mathtext.

Mathtext ships inside Matplotlib, so formulas render without a TeX
installation – essential for a standalone EXE.
"""
from __future__ import annotations

import io
from functools import lru_cache

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.font_manager import FontProperties


@lru_cache(maxsize=1024)
def render_latex_png(latex: str, size: float = 15.0, color: str = "#E8EAF6", dpi: int = 192) -> bytes:
    """Return PNG bytes (transparent background) of ``$latex$``.

    ``size`` is in points; ``dpi`` controls the pixel density of the image.
    Raises ``ValueError`` if mathtext cannot parse the expression.
    """
    figure = Figure(figsize=(0.01, 0.01))
    FigureCanvasAgg(figure)
    prop = FontProperties(size=size, math_fontfamily="cm")
    figure.text(0, 0, f"${latex}$", fontproperties=prop, color=color)
    buffer = io.BytesIO()
    figure.savefig(buffer, dpi=dpi, format="png", transparent=True, bbox_inches="tight", pad_inches=0.03)
    return buffer.getvalue()
