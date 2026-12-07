"""Built-in self test: ``IntegralAreaCalculator.exe --self-test``.

Exercises the real code paths of the (frozen) application – symbolic solving,
numerical validation, formula rendering, graph rendering, PDF export and the
complete main window – and writes a report to
``%LOCALAPPDATA%\\IntegralAreaCalculator\\self_test.txt``.  Exit code 0 = all passed.
"""
from __future__ import annotations

import io
import tempfile
import time
import traceback
from pathlib import Path

import sympy as sp

from .error_handling import log_directory


def run_self_test(app) -> int:
    lines, failures = [], 0

    def check(name, func):
        nonlocal failures
        started = time.perf_counter()
        try:
            detail = func() or ""
            lines.append(f"PASS  {name}  ({time.perf_counter() - started:.2f}s) {detail}")
        except Exception:  # noqa: BLE001 - every failure is reported
            failures += 1
            lines.append(f"FAIL  {name}\n{traceback.format_exc()}")

    from mathematics import create_problems

    problems = create_problems()

    for problem in problems:
        def solve(p=problem):
            solution = p.solve()
            assert sp.simplify(solution.total_area - p.expected_area) == 0, solution.total_area
            assert solution.verified, solution.numeric_area
            return f"A = {solution.total_area} (numeric {solution.numeric_area:.10f})"

        check(f"problem {problem.number}: solve + verify", solve)

    def formulas():
        from visualization.math_renderer import render_latex_png

        count = 0
        for p in problems:
            for step in p.solve().steps:
                for latex in step.formulas:
                    assert render_latex_png(latex, 12, "#000000", 72).startswith(b"\x89PNG")
                    count += 1
        return f"{count} formulas"

    check("formula rendering (mathtext)", formulas)

    def graphs():
        from matplotlib.backends.backend_agg import FigureCanvasAgg
        from matplotlib.figure import Figure

        from visualization.graph_engine import GraphEngine

        for p in problems:
            figure = Figure()
            FigureCanvasAgg(figure)
            GraphEngine(figure).render(p, p.solve())
            figure.savefig(io.BytesIO(), format="png")

    check("graph rendering", graphs)

    def pdf():
        from .pdf_exporter import export_solution_pdf

        sizes = []
        with tempfile.TemporaryDirectory() as folder:
            for p in problems:
                path = Path(folder) / f"p{p.number}.pdf"
                export_solution_pdf(p, p.solve(), str(path))
                assert path.read_bytes().startswith(b"%PDF")
                sizes.append(path.stat().st_size // 1024)
        return f"sizes KB {sizes}"

    check("PDF export", pdf)

    def window():
        from PySide6.QtCore import QEventLoop, QTimer

        from .main_window import MainWindow
        from .navigation import ABOUT, FORMULAS, problem_key

        def pump(ms):
            loop = QEventLoop()
            QTimer.singleShot(ms, loop.quit)
            loop.exec()

        win = MainWindow()
        win.show()
        pump(300)
        for p in problems:
            win.navigate(problem_key(p.number))
            view = win._page(problem_key(p.number))
            view.show_graph_btn.click()
            view.show_solution_btn.click()
            pump(2500)
            assert view.graph.has_graph
            assert win.progress.is_completed(p.number)
            view.reset_btn.click()
        win.navigate(FORMULAS)
        win.navigate(ABOUT)
        pump(300)
        win.close()
        return f"progress {win.progress.count}/{win.progress.total}"

    check("main window, navigation, buttons", window)

    report = log_directory() / "self_test.txt"
    status = "ALL TESTS PASSED" if failures == 0 else f"{failures} TEST(S) FAILED"
    report.write_text("\n".join(lines + ["", status]), encoding="utf-8")
    return 0 if failures == 0 else 1
