"""Design tokens and the Qt stylesheet of the application.

The stylesheet is generated from Python constants (instead of a loose .qss
file) so that the same colours are shared by the Qt widgets, the Matplotlib
graphs and the rendered formulas, and so that nothing has to be bundled as an
external data file inside the standalone EXE.
"""
from __future__ import annotations


class Colors:
    BG = "#0A0F24"            # dark navy window background
    SIDEBAR = "#0C1230"
    SURFACE = "#121939"       # cards
    SURFACE_ALT = "#18204A"   # raised elements / hover
    BORDER = "#242D5C"
    BORDER_STRONG = "#34407A"

    PRIMARY = "#8B5CF6"       # purple
    PRIMARY_LIGHT = "#A78BFA"
    PRIMARY_DARK = "#6D28D9"
    ACCENT = "#22D3EE"        # cyan
    ACCENT_DARK = "#0891B2"
    PINK = "#F472B6"

    TEXT = "#E8EAF6"
    TEXT_MUTED = "#9AA3C7"
    TEXT_FAINT = "#6B7499"

    SUCCESS = "#34D399"
    WARNING = "#FBBF24"
    DANGER = "#F87171"


class Fonts:
    FAMILY = "Segoe UI"
    FALLBACKS = ("Segoe UI", "Tahoma", "Arial")
    BASE_SIZE = 10  # points


def build_stylesheet() -> str:
    c = Colors
    gradient = (
        f"qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {c.PRIMARY}, stop:1 {c.ACCENT_DARK})"
    )
    gradient_hover = (
        f"qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {c.PRIMARY_LIGHT}, stop:1 {c.ACCENT})"
    )
    return f"""
* {{
    font-family: "{Fonts.FAMILY}", "Tahoma";
    color: {c.TEXT};
    outline: none;
}}
QMainWindow, QWidget#Root {{ background: {c.BG}; }}
QWidget#Page {{ background: {c.BG}; }}
QToolTip {{
    background: {c.SURFACE_ALT}; color: {c.TEXT};
    border: 1px solid {c.BORDER_STRONG}; border-radius: 6px; padding: 6px 8px;
}}

/* ---------------------------------------------------------------- sidebar */
QFrame#Sidebar {{
    background: {c.SIDEBAR};
    border-left: 1px solid {c.BORDER};
}}
QLabel#AppName {{ font-size: 13.5pt; font-weight: 700; }}
QLabel#AppTagline {{ color: {c.TEXT_MUTED}; font-size: 9pt; }}
QLabel#SidebarSection {{
    color: {c.TEXT_FAINT}; font-size: 8.5pt; font-weight: 600;
    padding: 10px 14px 4px 14px;
}}
QPushButton#NavButton {{
    text-align: right; padding: 10px 16px; border: none; border-radius: 10px;
    background: transparent; color: {c.TEXT_MUTED}; font-size: 10.5pt;
}}
QPushButton#NavButton:hover {{ background: {c.SURFACE}; color: {c.TEXT}; }}
QPushButton#NavButton:checked {{
    background: qlineargradient(x1:1, y1:0, x2:0, y2:0,
        stop:0 rgba(139, 92, 246, 35%), stop:1 rgba(34, 211, 238, 06%));
    color: {c.TEXT}; font-weight: 600;
    border-right: 3px solid {c.ACCENT};
}}

/* ------------------------------------------------------------------ cards */
QFrame#Card, QFrame#ProblemCard, QFrame#StepCard {{
    background: {c.SURFACE};
    border: 1px solid {c.BORDER};
    border-radius: 16px;
}}
QFrame#ProblemCard:hover {{ border: 1px solid {c.PRIMARY}; background: {c.SURFACE_ALT}; }}
QFrame#HeroCard {{
    border-radius: 20px;
    border: 1px solid {c.BORDER_STRONG};
    background: qlineargradient(x1:1, y1:0, x2:0, y2:1,
        stop:0 #2A1E6B, stop:0.55 #151D49, stop:1 #0C3A52);
}}
QFrame#ResultCard {{
    border-radius: 16px; border: 1px solid {c.ACCENT_DARK};
    background: qlineargradient(x1:1, y1:0, x2:0, y2:1,
        stop:0 rgba(139, 92, 246, 35%), stop:1 rgba(34, 211, 238, 20%));
}}
QFrame#NoteCard {{
    border-radius: 16px; border: 1px solid rgba(251, 191, 36, 55%);
    background: rgba(251, 191, 36, 07%);
}}
QFrame#CheckCard {{
    border-radius: 16px; border: 1px solid rgba(52, 211, 153, 55%);
    background: rgba(52, 211, 153, 07%);
}}
QFrame#FormulaBox {{
    background: rgba(10, 15, 36, 55%);
    border: 1px solid {c.BORDER}; border-radius: 10px;
}}
QFrame#Divider {{ background: {c.BORDER}; max-height: 1px; min-height: 1px; border: none; }}

/* ------------------------------------------------------------- typography */
QLabel#PageTitle {{ font-size: 20pt; font-weight: 700; }}
QLabel#PageSubtitle {{ color: {c.TEXT_MUTED}; font-size: 10.5pt; }}
QLabel#HeroTitle {{ font-size: 24pt; font-weight: 800; }}
QLabel#HeroText {{ color: #C9CEEA; font-size: 11pt; }}
QLabel#SectionTitle {{ font-size: 13.5pt; font-weight: 700; }}
QLabel#CardTitle {{ font-size: 12.5pt; font-weight: 700; }}
QLabel#Body {{ color: #CDD2EC; font-size: 10.5pt; }}
QLabel#Muted {{ color: {c.TEXT_MUTED}; font-size: 9.5pt; }}
QLabel#Badge {{
    background: rgba(139, 92, 246, 18%); color: {c.PRIMARY_LIGHT};
    border: 1px solid rgba(139, 92, 246, 45%); border-radius: 9px;
    padding: 3px 10px; font-size: 9pt; font-weight: 600;
}}
QLabel#BadgeCyan {{
    background: rgba(34, 211, 238, 12%); color: {c.ACCENT};
    border: 1px solid rgba(34, 211, 238, 45%); border-radius: 9px;
    padding: 3px 10px; font-size: 9pt; font-weight: 600;
}}
QLabel#BadgeDone {{
    background: rgba(52, 211, 153, 14%); color: {c.SUCCESS};
    border: 1px solid rgba(52, 211, 153, 50%); border-radius: 9px;
    padding: 3px 10px; font-size: 9pt; font-weight: 600;
}}
QLabel#StepNumber {{
    background: {gradient}; color: white; border-radius: 15px;
    font-weight: 700; font-size: 10.5pt;
    min-width: 30px; max-width: 30px; min-height: 30px; max-height: 30px;
}}
QLabel#StatValue {{ font-size: 20pt; font-weight: 800; color: {c.ACCENT}; }}
QLabel#ResultValue {{ font-size: 15pt; font-weight: 800; }}

/* ---------------------------------------------------------------- buttons */
QPushButton {{
    background: {c.SURFACE_ALT}; border: 1px solid {c.BORDER_STRONG};
    border-radius: 10px; padding: 8px 16px; font-size: 10pt; font-weight: 600;
}}
QPushButton:hover {{ background: #222B5E; border-color: {c.PRIMARY_LIGHT}; }}
QPushButton:pressed {{ background: #1A2250; }}
QPushButton:disabled {{ color: {c.TEXT_FAINT}; border-color: {c.BORDER}; background: {c.SURFACE}; }}
QPushButton[variant="primary"] {{ background: {gradient}; border: none; color: white; }}
QPushButton[variant="primary"]:hover {{ background: {gradient_hover}; }}
QPushButton[variant="primary"]:disabled {{ background: #2A2F55; color: {c.TEXT_FAINT}; }}
QPushButton[variant="ghost"] {{ background: transparent; border: 1px solid {c.BORDER_STRONG}; }}
QPushButton[variant="ghost"]:hover {{ background: {c.SURFACE_ALT}; }}
QPushButton[variant="danger"] {{
    background: rgba(248, 113, 113, 10%); border: 1px solid rgba(248, 113, 113, 50%);
    color: {c.DANGER};
}}
QPushButton[variant="danger"]:hover {{ background: rgba(248, 113, 113, 22%); }}

/* ------------------------------------------------------------ misc widgets */
QProgressBar {{
    background: {c.BG}; border: 1px solid {c.BORDER}; border-radius: 6px;
    min-height: 10px; max-height: 10px; text-align: center; font-size: 1px;
}}
QProgressBar::chunk {{ background: {gradient}; border-radius: 5px; }}

QScrollArea, QScrollArea > QWidget > QWidget {{ background: transparent; border: none; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 4px 2px; }}
QScrollBar::handle:vertical {{ background: {c.BORDER_STRONG}; border-radius: 3px; min-height: 40px; }}
QScrollBar::handle:vertical:hover {{ background: {c.PRIMARY}; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px 4px; }}
QScrollBar::handle:horizontal {{ background: {c.BORDER_STRONG}; border-radius: 3px; min-width: 40px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}

QSplitter::handle {{ background: transparent; width: 8px; }}
QSplitter::handle:hover {{ background: rgba(139, 92, 246, 25%); border-radius: 3px; }}

QMessageBox, QDialog {{ background: {c.SURFACE}; }}
QMessageBox QLabel {{ font-size: 10.5pt; }}
QMessageBox QPushButton {{ min-width: 90px; }}
"""
