# Integral Area Calculator — حاسبة المساحات بالتكامل

An educational Windows desktop application (Arabic, right-to-left interface) that shows how
areas are computed with **definite integration**. It solves three problems *for real* with a
symbolic engine (SymPy), validates every answer numerically (NumPy, Simpson's rule), draws
interactive graphs with shaded areas (Matplotlib) and presents everything in a modern dark
PySide6 interface. It ships as **one standalone `.exe`**.

| # | Problem | Result |
|---|---------|--------|
| 1 | Area between `f(x) = x³ − 4x` and the x-axis on `[−2, 2]` | **A = 8** |
| 2 | Area between `f(x) = x² + 2` and `g(x) = 2x + 2` | **A = 4/3** |
| 3 | Area under `f(x) = 2 sin(x)` on `[0, π]` | **A = 4** |

## Running the EXE

The EXE is not stored in this repository. Build it with `.\build.ps1` (see
[Building the EXE](#building-the-exe)); the result, `dist\IntegralAreaCalculator.exe`, is the whole application. Copy it to any Windows 10/11
(64-bit) computer and double-click it. You do not need Python or any libraries. The first launch takes a few
seconds because the single-file EXE unpacks itself to a temporary folder.

To check that the EXE works on a new computer, run its built-in self test. It solves and checks
all three problems, renders every formula and graph, exports test PDFs and clicks through the
whole interface. The result is written to `%LOCALAPPDATA%\IntegralAreaCalculator\self_test.txt`.

```powershell
.\dist\IntegralAreaCalculator.exe --self-test
```

## Running from source

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python main.py
```

Run the automated mathematics tests:

```powershell
.venv\Scripts\python -m unittest discover -s tests -v
```

## Building the EXE

The simplest way is the build script, which creates the virtual environment, installs the
dependencies, runs the tests, generates the icon and runs PyInstaller:

```powershell
.\build.ps1
```

Or the steps by hand:

```powershell
.venv\Scripts\python tools\make_icon.py
.venv\Scripts\python -m PyInstaller --clean --noconfirm IntegralAreaCalculator.spec
```

The output is **`dist\IntegralAreaCalculator.exe`**.

The spec file is equivalent to
`pyinstaller --onefile --windowed --name IntegralAreaCalculator main.py`, and adds the icon,
the Matplotlib Qt backend, hidden imports and the exclusion of unused packages such as Tk and
QtWebEngine. That plain command also works, because the app has **no external data files**:
the stylesheet, logo and icon are all generated in code.

## Features

* Dashboard with a welcome section, a short explanation of definite integration, progress
  tracking, three problem cards and an About section.
* A sidebar for navigation, a formulas reference page, a project information page, and an exit button that asks for confirmation.
* A problem screen with the description, the given data, the interval and the step-by-step solution on the
  left, and a large interactive graph on the right. Its buttons are **Show Solution / Hide Solution /
  Show Graph / Reset / Export PDF / Back to Dashboard**.
* Animations: fading page transitions, steps that appear one after another, and curves that draw from left to
  right while the shading fades in.
* Interactive graphs: mouse-wheel zoom, drag to pan, double-click to reset the view, a live
  `x / f(x) / g(x)` read-out, and saving the graph as a PNG.
* PDF export of the full solution and the graph (Qt `QPdfWriter`, correct Arabic shaping).
* A global error handler: an unexpected error is shown in a dialog and logged to
  `%LOCALAPPDATA%\IntegralAreaCalculator\error.log`.

## How the mathematics works (nothing is hard-coded)

`mathematics/integration_engine.py`:

1. **Roots and intersections**: `sympy.solveset` over the exact interval. Every root is
   checked by substituting it back into the function.
2. **Sign analysis**: the interval is split at the roots and each piece is tested at its
   midpoint. This decides whether the curve is above or below the axis, and which curve is on top.
3. **Definite integrals**: the antiderivative is evaluated as `F(b) − F(a)` and compared
   with SymPy's direct definite integral. If the two disagree, the engine raises an error.
4. **Area**: the sum of `|∫ f|` over the pieces, or `∫ (upper − lower)` for two curves.
5. **Numerical check**: a composite Simpson rule (200,000 panels) on `|f|` or `|f − g|`
   must agree with the exact area to within 1e-6.

Each problem turns the engine's result into Arabic explanation steps and LaTeX formulas. The
formulas are drawn with Matplotlib *mathtext*, so no TeX installation is needed.

## Project structure

```
IntegralAreaCalculator/
├── main.py                     entry point (QApplication, RTL, theme, splash screen)
├── IntegralAreaCalculator.spec PyInstaller configuration (one-file, windowed)
├── build.ps1                   one-command build script
├── requirements.txt
├── app/                        user interface (PySide6)
│   ├── main_window.py          window, page stack, fade transitions, exit
│   ├── navigation.py           sidebar + progress indicator
│   ├── dashboard.py            dashboard and problem cards
│   ├── problem_view.py         problem details screen and step cards
│   ├── graph_widget.py         interactive animated Matplotlib canvas
│   ├── formulas_page.py        formulas reference
│   ├── about_page.py           project information
│   ├── pdf_exporter.py         PDF export
│   ├── widgets.py              cards, formula views, logo, animations
│   ├── progress.py             completed-problems tracker
│   ├── error_handling.py       global exception hook and logging
│   └── config.py               app name, version, project info (edit me)
├── mathematics/
│   ├── integration_engine.py   symbolic engine + numerical validation
│   ├── models.py               result, step and solution data classes
│   ├── base_problem.py         problem base classes + step builders
│   ├── latex_format.py         SymPy → mathtext LaTeX helpers
│   ├── problem_one.py, problem_two.py, problem_three.py
├── visualization/
│   ├── graph_engine.py         curves, shaded regions, labels (dark + light themes)
│   └── math_renderer.py        LaTeX → PNG via Matplotlib mathtext
├── resources/
│   ├── styles/theme.py         colour tokens + Qt stylesheet
│   └── icons/app.ico           EXE icon (generated by tools/make_icon.py)
├── tools/make_icon.py
└── tests/test_mathematics.py
```

## Personalising

Put your name, supervisor and university in `PROJECT_INFO` in `app/config.py`. They then
appear on the "About the project" page. Fields left empty are hidden. Rebuild the EXE afterwards.
