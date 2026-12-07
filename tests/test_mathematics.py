"""Automated checks of the mathematics (run: python -m unittest discover -s tests -v)."""
from __future__ import annotations

import io
import os
import sys
import unittest

import sympy as sp

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mathematics import IntegrationEngine, ProblemOne, ProblemThree, ProblemTwo, create_problems  # noqa: E402
from mathematics.integration_engine import X  # noqa: E402
from mathematics.models import MathEngineError  # noqa: E402


class EngineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = IntegrationEngine()

    def test_roots_in_interval(self):
        self.assertEqual(self.engine.roots_in_interval(X**3 - 4 * X, -2, 2), [-2, 0, 2])
        self.assertEqual(self.engine.roots_in_interval(2 * sp.sin(X), 0, sp.pi), [0, sp.pi])

    def test_definite_integral(self):
        self.assertEqual(self.engine.definite_integral(X**3 - 4 * X, -2, 0), 4)
        self.assertEqual(self.engine.definite_integral(X**3 - 4 * X, 0, 2), -4)
        self.assertEqual(self.engine.definite_integral(2 * sp.sin(X), 0, sp.pi), 4)

    def test_intersections(self):
        points = self.engine.intersections(X**2 + 2, 2 * X + 2)
        self.assertEqual(points, [(0, 2), (2, 6)])

    def test_numeric_integral_matches_exact(self):
        numeric = self.engine.numeric_integral(X**2, 0, 3)
        self.assertAlmostEqual(numeric, 9.0, places=9)

    def test_invalid_interval_raises(self):
        with self.assertRaises(MathEngineError):
            self.engine.area_under_curve(X, 2, 1)

    def test_not_enough_intersections_raises(self):
        with self.assertRaises(MathEngineError):
            self.engine.area_between(X**2, X**2 + 1)


class ProblemTests(unittest.TestCase):
    def test_problem_one(self):
        solution = ProblemOne().solve()
        result = solution.result
        self.assertEqual(solution.total_area, 8)
        self.assertEqual([r.sign for r in result.regions], [1, -1])
        self.assertEqual([r.integral for r in result.regions], [4, -4])
        self.assertEqual(result.net_integral, 0)
        self.assertTrue(solution.verified)

    def test_problem_two(self):
        solution = ProblemTwo().solve()
        result = solution.result
        self.assertEqual(solution.total_area, sp.Rational(4, 3))
        region = result.regions[0]
        self.assertEqual(region.upper, 2 * X + 2)  # the line is above the parabola
        self.assertEqual((result.a, result.b), (0, 2))
        self.assertTrue(solution.verified)

    def test_problem_three(self):
        solution = ProblemThree().solve()
        self.assertEqual(solution.total_area, 4)
        self.assertEqual(solution.result.regions[0].sign, 1)
        self.assertTrue(solution.verified)

    def test_expected_areas_and_steps(self):
        for problem in create_problems():
            solution = problem.solve()
            self.assertEqual(sp.simplify(solution.total_area - problem.expected_area), 0, problem.number)
            self.assertGreaterEqual(len(solution.steps), 6)
            self.assertEqual(sum(step.kind == "result" for step in solution.steps), 1)

    def test_every_formula_renders(self):
        from visualization.math_renderer import render_latex_png

        for problem in create_problems():
            formulas = list(problem.given_latex) + [problem.interval_latex, problem.card_formula]
            for step in problem.solve().steps:
                formulas.extend(step.formulas)
            for latex in formulas:
                png = render_latex_png(latex, 12, "#000000", 72)
                self.assertTrue(png.startswith(b"\x89PNG"), latex)

    def test_graphs_render(self):
        from matplotlib.backends.backend_agg import FigureCanvasAgg
        from matplotlib.figure import Figure

        from visualization.graph_engine import GraphEngine

        for problem in create_problems():
            figure = Figure()
            FigureCanvasAgg(figure)
            info = GraphEngine(figure).render(problem, problem.solve())
            self.assertTrue(info.curves)
            figure.savefig(io.BytesIO(), format="png")


if __name__ == "__main__":
    unittest.main()
