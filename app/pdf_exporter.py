"""Exports a worked solution (text, formulas and graph) to a PDF file.

Qt's own ``QPdfWriter`` + ``QTextDocument`` are used, so Arabic text is
shaped and laid out right-to-left correctly and no extra PDF library has to
be bundled in the EXE.
"""
from __future__ import annotations

import datetime
import html
import io

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from PySide6.QtCore import QMarginsF, Qt, QUrl
from PySide6.QtGui import QFont, QImage, QPageLayout, QPageSize, QPdfWriter, QTextDocument, QTextOption

from visualization.graph_engine import GraphEngine, GraphTheme
from visualization.math_renderer import render_latex_png

from .config import APP_NAME_AR, APP_NAME_EN, APP_VERSION

FORMULA_DPI = 220
SCREEN_DPI = 96  # QTextDocument lays out in screen pixels, then scales to the page
INK = "#141A33"
STEP_COLORS = {"result": "#6D28D9", "note": "#B45309", "check": "#047857", "normal": "#0E7490"}


class PdfExporter:
    """Builds an RTL HTML document with embedded images and prints it to PDF."""

    def __init__(self) -> None:
        self._document = QTextDocument()
        self._counter = 0

    def _add_image(self, image: QImage) -> str:
        self._counter += 1
        name = f"image{self._counter}.png"
        self._document.addResource(QTextDocument.ResourceType.ImageResource, QUrl(name), image)
        return name

    def _formula_html(self, latex: str, size: float = 12.5, color: str = INK) -> str:
        image = QImage.fromData(render_latex_png(latex, size, color, FORMULA_DPI))
        name = self._add_image(image)
        width = round(image.width() * SCREEN_DPI / FORMULA_DPI)
        height = round(image.height() * SCREEN_DPI / FORMULA_DPI)
        if width > 640:  # keep very long formulas inside the page width
            height = round(height * 640 / width)
            width = 640
        return f'<p align="center" dir="ltr"><img src="{name}" width="{width}" height="{height}"></p>'

    def _graph_html(self, problem, solution) -> str:
        figure = Figure(figsize=(8, 5.2))
        FigureCanvasAgg(figure)
        GraphEngine(figure, GraphTheme.light()).render(problem, solution)
        buffer = io.BytesIO()
        figure.savefig(buffer, format="png", dpi=170, facecolor="white")
        image = QImage.fromData(buffer.getvalue())
        name = self._add_image(image)
        width = 620
        height = round(image.height() * width / image.width())
        return f'<p align="center"><img src="{name}" width="{width}" height="{height}"></p>'

    @staticmethod
    def _text(text: str) -> str:
        return "<br>".join(html.escape(line) for line in text.split("\n"))

    def build_html(self, problem, solution) -> str:
        parts = [
            f'<h1 style="color:#4C1D95;">{html.escape(APP_NAME_AR)}</h1>',
            f'<p style="color:#5A6285;">{APP_NAME_EN} — الحل التفصيلي للمسألة {problem.number}</p>',
            "<hr>",
            f'<h2 style="color:#0E7490;">المسألة {problem.number}: {html.escape(problem.title)}</h2>',
            f"<p>{html.escape(problem.statement)}</p>",
            "<h3>المعطيات</h3>",
        ]
        parts += [self._formula_html(latex, 14) for latex in problem.given_latex]
        parts.append(self._formula_html(rf"\mathrm{{Interval:}}\ {problem.interval_latex}", 12))
        parts.append("<h3>المطلوب</h3><ul>")
        parts += [f"<li>{html.escape(item)}</li>" for item in problem.requirements]
        parts.append("</ul><h3>التمثيل البياني</h3>")
        parts.append(self._graph_html(problem, solution))
        parts.append("<h2 style='color:#0E7490;'>الحل خطوة بخطوة</h2>")
        for index, step in enumerate(solution.steps, start=1):
            color = STEP_COLORS.get(step.kind, STEP_COLORS["normal"])
            parts.append(f'<h3 style="color:{color};">{index}. {html.escape(step.title)}</h3>')
            parts.append(f"<p>{self._text(step.text)}</p>")
            size = 15 if step.kind == "result" else 12.5
            parts += [self._formula_html(latex, size) for latex in step.formulas]
        parts.append("<hr>")
        parts.append(
            f'<p style="color:#5A6285;">تم إنشاء هذا الملف بواسطة {APP_NAME_EN} {APP_VERSION} '
            f"بتاريخ {datetime.date.today():%Y-%m-%d}.</p>"
        )
        return f'<html><body dir="rtl">{"".join(parts)}</body></html>'

    def export(self, problem, solution, path: str) -> None:
        document = self._document
        document.setDefaultFont(QFont("Segoe UI", 10))
        option = QTextOption()
        option.setTextDirection(Qt.LayoutDirection.RightToLeft)
        option.setAlignment(Qt.AlignmentFlag.AlignRight)
        option.setWrapMode(QTextOption.WrapMode.WordWrap)
        document.setDefaultTextOption(option)
        document.setDefaultStyleSheet(
            f"body {{ color: {INK}; }} h1 {{ font-size: 20pt; }} h2 {{ font-size: 15pt; }}"
            " h3 { font-size: 12pt; } p, li { font-size: 10.5pt; }"
        )
        document.setHtml(self.build_html(problem, solution))

        writer = QPdfWriter(path)
        writer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
        writer.setPageMargins(QMarginsF(16, 16, 16, 16), QPageLayout.Unit.Millimeter)
        writer.setResolution(300)
        writer.setTitle(f"{APP_NAME_EN} - Problem {problem.number}")
        writer.setCreator(f"{APP_NAME_EN} {APP_VERSION}")
        document.print_(writer)


def export_solution_pdf(problem, solution, path: str) -> None:
    PdfExporter().export(problem, solution, path)
