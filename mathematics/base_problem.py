"""Abstract problem definitions and the shared step-by-step solution builders."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional

import sympy as sp

from .integration_engine import IntegrationEngine, default_engine
from .latex_format import (
    decimal,
    tex,
    tex_integral,
    tex_interval,
    tex_list,
    tex_paren,
    tex_substitution,
)
from .models import CurveAreaResult, Solution, Step

LRI, PDI = "⁦", "⁩"  # Unicode "left-to-right isolate" for math inside Arabic text
NBSP = "\u00a0"  # keeps a short formula on one line


def ltr(text: str) -> str:
    """Keep a left-to-right snippet (numbers, intervals) intact inside Arabic text."""
    return f"{LRI}{text.replace(' ', NBSP)}{PDI}"


def plain(expr) -> str:
    """Short plain-text form of an exact value, e.g. ``-2``, ``4/3``, ``π/2``."""
    text = sp.sstr(sp.sympify(expr))
    return text.replace("**", "^").replace("*", "").replace("pi", "π")


def plain_interval(a, b) -> str:
    return ltr(f"[{plain(a)}, {plain(b)}]")


def scientific_tex(value: float) -> str:
    if value == 0:
        return "0"
    mantissa, exponent = f"{value:.1e}".split("e")
    return rf"{mantissa} \times 10^{{{int(exponent)}}}"


class Problem(ABC):
    """Base class of every problem shown in the application."""

    number: int = 0
    title: str = ""
    short_title: str = ""  # used in the navigation sidebar
    category: str = ""
    card_description: str = ""
    statement: str = ""
    requirements: tuple = ()
    expected_area: sp.Expr = sp.S.Zero  # used only by the automated tests
    graph_options: dict = {}

    def __init__(self, engine: Optional[IntegrationEngine] = None) -> None:
        self.engine = engine or default_engine()
        self._solution: Optional[Solution] = None

    @property
    def x(self) -> sp.Symbol:
        return self.engine.x

    # ----------------------------------------------------------- description
    @property
    @abstractmethod
    def given_latex(self) -> tuple:
        """LaTeX of the given functions."""

    @property
    def card_formula(self) -> str:
        return self.given_latex[0]

    @property
    @abstractmethod
    def interval_latex(self) -> str:
        """LaTeX of the integration interval."""

    # -------------------------------------------------------------- solving
    def solve(self) -> Solution:
        """Solve the problem (cached – the mathematics never changes)."""
        if self._solution is None:
            result = self._compute()
            steps = tuple(self._build_steps(result))
            self._solution = Solution(
                problem_number=self.number,
                steps=steps,
                total_area=result.total_area,
                area_latex=f"A = {tex(result.total_area)}",
                numeric_area=result.numeric_area,
                verified=result.verified,
                result=result,
            )
        return self._solution

    @abstractmethod
    def _compute(self):
        """Run the engine and return its result object."""

    @abstractmethod
    def _build_steps(self, result) -> list:
        """Translate the engine result into explained solution steps."""

    # ------------------------------------------------------- shared steps
    def _area_result_steps(self, result, area_terms: list) -> list:
        """Final result + numerical verification steps (common to all problems)."""
        total = result.total_area
        approx = "" if total.is_Integer else rf" \approx {decimal(total)}"
        formulas = []
        if len(area_terms) > 1:
            formulas.append("A = " + " + ".join(area_terms) + f" = {tex(total)}")
        formulas.append(rf"A = {tex(total)}{approx}")
        result_step = Step(
            title="النتيجة النهائية",
            text=f"المساحة الكلية المحصورة تساوي {ltr(plain(total))} وحدة مربعة.",
            formulas=tuple(formulas),
            kind="result",
        )
        status = "✔ النتيجة صحيحة" if result.verified else "✘ يوجد اختلاف"
        check_step = Step(
            title="التحقق العددي من النتيجة",
            text=(
                "للتأكد من صحة الحل التحليلي حسبنا المساحة عددياً بطريقة سمبسون المركّبة "
                f"باستخدام {ltr(f'{self.engine.samples:,}')} فترة جزئية، ثم قارنّا القيمتين. "
                f"{status}: الفرق بين القيمتين أصغر من حدّ التسامح."
            ),
            formulas=(
                rf"A_{{\mathrm{{numeric}}}} \approx {result.numeric_area:.8f}",
                rf"\left|A_{{\mathrm{{exact}}}} - A_{{\mathrm{{numeric}}}}\right| \approx {scientific_tex(result.absolute_error)}",
            ),
            kind="check",
        )
        return [result_step, check_step]


class CurveAreaProblem(Problem):
    """A problem of the form: area between ``y = f(x)`` and the x-axis on [a, b]."""

    function: sp.Expr = sp.S.Zero
    a: sp.Expr = sp.S.Zero
    b: sp.Expr = sp.S.One

    @property
    def given_latex(self) -> tuple:
        return (f"f(x) = {tex(self.function)}",)

    @property
    def interval_latex(self) -> str:
        return tex_interval(self.a, self.b)

    def _compute(self) -> CurveAreaResult:
        return self.engine.area_under_curve(self.function, self.a, self.b)

    # Hooks that concrete problems may override to add subject-specific detail
    def root_formulas(self, result: CurveAreaResult) -> list:
        f = result.function
        formulas = [f"f(x) = 0", f"{tex(f)} = 0"]
        factored = sp.factor(f)
        if factored != f:
            formulas.append(f"{tex(factored)} = 0")
        formulas.append(tex_list(result.roots))
        return formulas

    def root_explanation(self, result: CurveAreaResult) -> str:
        return "نحلّ المعادلة بالتحليل إلى العوامل:"

    def antiderivative_rules(self) -> list:
        return [r"\int\, x^{n}\,dx = \frac{x^{n+1}}{n+1} + C"]

    # Step builder -------------------------------------------------------
    def _build_steps(self, result: CurveAreaResult) -> list:
        f, F, x = result.function, result.antiderivative, self.x
        a, b = result.a, result.b
        steps = []

        steps.append(Step(
            title="المعطيات",
            text=(
                "لدينا الدالة f المعرّفة على فترة التكامل "
                f"{plain_interval(a, b)}، والمطلوب حساب المساحة المحصورة بين منحنى الدالة "
                "ومحور السينات على هذه الفترة."
            ),
            formulas=(f"f(x) = {tex(f)}", rf"x \in {tex_interval(a, b)}"),
        ))

        interior = [r for r in result.roots if float(a) < float(r) < float(b)]
        if interior:
            split_text = (
                f"الجذور الداخلية {ltr(', '.join(plain(r) for r in interior))} تقسم الفترة إلى "
                f"{len(result.regions)} فترات جزئية، تحافظ الدالة في كل منها على إشارة ثابتة."
            )
        else:
            split_text = (
                "لا توجد جذور داخل الفترة (الجذور تقع على طرفيها فقط)، لذلك لا تغيّر الدالة "
                "إشارتها على الفترة ولا نحتاج إلى تقسيم التكامل."
            )
        steps.append(Step(
            title="إيجاد نقاط التقاطع مع محور السينات",
            text=(
                f"نقاط تقاطع المنحنى مع محور السينات هي حلول المعادلة {ltr('f(x) = 0')}. "
                f"{self.root_explanation(result)}\n{split_text}"
            ),
            formulas=tuple(self.root_formulas(result)),
        ))

        lines, formulas = [], []
        for region in result.regions:
            positive = region.sign > 0
            where = "فوق" if positive else "تحت"
            word = "موجبة" if positive else "سالبة"
            lines.append(
                f"• على الفترة {plain_interval(region.left, region.right)}: الدالة {word} "
                f"⇐ المنحنى {where} محور السينات."
            )
            relation = ">" if positive else "<"
            formulas.append(
                rf"f\left({tex(region.test_point)}\right) = "
                rf"{tex_substitution(f, x, region.test_point)} = {tex(region.test_value)} {relation} 0"
            )
        steps.append(Step(
            title="تحديد المناطق الموجبة والسالبة",
            text="نختار نقطة اختبار من داخل كل فترة جزئية ونعوّض بها في الدالة لمعرفة إشارتها:\n"
            + "\n".join(lines),
            formulas=tuple(formulas),
        ))

        abs_terms = [rf"\left|{tex_integral(f, r.left, r.right)}\right|" for r in result.regions]
        signed_terms = []
        for r in result.regions:
            operator = "-" if r.sign < 0 else ("+" if signed_terms else "")
            signed_terms.append(f"{operator} {tex_integral(f, r.left, r.right)}".strip())
        if len(result.regions) > 1 or result.regions[0].sign < 0:
            setup_text = (
                "المساحة كمية موجبة دائماً، لذلك نأخذ القيمة المطلقة لتكامل كل فترة جزئية، "
                "أي نعكس إشارة التكامل في المناطق التي يقع فيها المنحنى تحت محور السينات:"
            )
            setup = ("A = " + " + ".join(abs_terms), "A = " + " ".join(signed_terms))
        else:
            setup_text = (
                "بما أن الدالة موجبة على كامل الفترة فإن المساحة تساوي التكامل المحدد مباشرة:"
            )
            setup = (f"A = {tex_integral(f, a, b)}",)
        steps.append(Step(title="تقسيم التكامل وكتابة صيغة المساحة", text=setup_text, formulas=setup))

        steps.append(Step(
            title="إيجاد الدالة الأصلية",
            text=f"نوجد الدالة الأصلية {ltr('F(x)')} (المشتقة العكسية) باستخدام قاعدة التكامل المناسبة "
            "(نهمل ثابت التكامل C لأنه يُحذف في التكامل المحدد):",
            formulas=tuple(self.antiderivative_rules()) + (rf"F(x) = \int\, \left({tex(f)}\right)\,dx = {tex(F)}",),
        ))

        area_terms = []
        for region in result.regions:
            lo, hi = region.left, region.right
            F_hi, F_lo = self.engine.evaluate(F, hi), self.engine.evaluate(F, lo)
            label = f"A_{{{region.index}}}" if len(result.regions) > 1 else "A"
            if region.sign < 0:
                verdict = (
                    f"قيمة التكامل سالبة لأن المنحنى تحت محور السينات، لذلك المساحة هي قيمته "
                    f"المطلقة: {ltr(plain(region.area))} وحدة مربعة."
                )
                area_line = rf"{label} = \left|{tex(region.integral)}\right| = {tex(region.area)}"
            else:
                verdict = f"قيمة التكامل موجبة، فهي تساوي المساحة مباشرة: {ltr(plain(region.area))} وحدة مربعة."
                area_line = rf"{label} = {tex(region.area)}"
            area_terms.append(tex(region.area))
            evaluation = [
                rf"{tex_integral(f, lo, hi)} = \left[{tex(F)}\right]_{{{tex(lo)}}}^{{{tex(hi)}}}"
                rf" = F\left({tex(hi)}\right) - F\left({tex(lo)}\right)",
                rf"F\left({tex(hi)}\right) = {tex_substitution(F, x, hi)} = {tex(F_hi)}",
                rf"F\left({tex(lo)}\right) = {tex_substitution(F, x, lo)} = {tex(F_lo)}",
                rf"{tex_integral(f, lo, hi)} = {tex_paren(F_hi)} - {tex_paren(F_lo)} = {tex(region.integral)}",
            ]
            if len(result.regions) > 1 or region.sign < 0:
                evaluation.append(area_line)  # single positive region: the result step says it
            steps.append(Step(
                title=f"حساب التكامل على الفترة {plain_interval(lo, hi)}",
                text="نطبّق النظرية الأساسية في التفاضل والتكامل: "
                + ltr("∫ f(x) dx = F(b) − F(a)") + "\n" + verdict,
                formulas=tuple(evaluation),
            ))

        final = self._area_result_steps(result, area_terms)
        steps.append(final[0])
        if sp.simplify(result.net_integral - result.total_area) != 0:
            steps.append(Step(
                title="ملاحظة مهمة: لماذا قسّمنا التكامل؟",
                text=(
                    "لو حسبنا التكامل مباشرة على الفترة كاملة دون تقسيم لحصلنا على "
                    f"{ltr(plain(result.net_integral))} وهو التكامل الصافي وليس المساحة؛ لأن "
                    "التكامل يحسب المساحات تحت محور السينات بإشارة سالبة فتُلغي جزءاً من المساحات فوقه."
                ),
                formulas=(
                    rf"{tex_integral(f, a, b)} = {tex(result.net_integral)} \neq {tex(result.total_area)}",
                ),
                kind="note",
            ))
        steps.append(final[1])
        return steps
