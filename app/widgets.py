"""Reusable UI building blocks: cards, formula views, logo, animations."""
from __future__ import annotations

from PySide6.QtCore import (
    QEasingCurve,
    QPointF,
    QPropertyAnimation,
    QRectF,
    QSize,
    Qt,
)
from PySide6.QtGui import (
    QColor,
    QFont,
    QIcon,
    QImage,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
)
from PySide6.QtWidgets import (
    QFrame,
    QGraphicsDropShadowEffect,
    QGraphicsOpacityEffect,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from resources.styles.theme import Colors
from visualization.math_renderer import render_latex_png

RENDER_SCALE = 2  # formulas are rendered at 2x for crisp text on high-DPI screens


# ------------------------------------------------------------------ helpers
def label(text: str = "", name: str = "Body", wrap: bool = True, selectable: bool = False) -> QLabel:
    widget = QLabel(text)
    widget.setObjectName(name)
    widget.setWordWrap(wrap)
    if selectable:
        widget.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    return widget


def button(text: str, variant: str = "", tooltip: str = "") -> QPushButton:
    widget = QPushButton(text)
    if variant:
        widget.setProperty("variant", variant)
    if tooltip:
        widget.setToolTip(tooltip)
    widget.setCursor(Qt.CursorShape.PointingHandCursor)
    return widget


def add_shadow(widget: QWidget, blur: int = 28, alpha: int = 110, dy: int = 8) -> QGraphicsDropShadowEffect:
    effect = QGraphicsDropShadowEffect(widget)
    effect.setBlurRadius(blur)
    effect.setOffset(0, dy)
    effect.setColor(QColor(0, 0, 0, alpha))
    widget.setGraphicsEffect(effect)
    return effect


def fade_in(widget: QWidget, duration: int = 320, on_finished=None) -> QPropertyAnimation:
    """Fade a widget in; the temporary opacity effect is removed afterwards."""
    effect = QGraphicsOpacityEffect(widget)
    effect.setOpacity(0.0)
    widget.setGraphicsEffect(effect)
    animation = QPropertyAnimation(effect, b"opacity", widget)
    animation.setDuration(duration)
    animation.setStartValue(0.0)
    animation.setEndValue(1.0)
    animation.setEasingCurve(QEasingCurve.Type.OutCubic)

    def finished():
        widget.setGraphicsEffect(None)
        if on_finished:
            on_finished()

    animation.finished.connect(finished)
    animation.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)
    return animation


# -------------------------------------------------------------------- cards
class Card(QFrame):
    """Rounded surface with a vertical layout."""

    def __init__(self, name: str = "Card", spacing: int = 10, margins: int = 20, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName(name)
        self.layout_ = QVBoxLayout(self)
        self.layout_.setContentsMargins(margins, margins, margins, margins)
        self.layout_.setSpacing(spacing)

    def add(self, widget, stretch: int = 0, alignment=None):
        if alignment is None:
            self.layout_.addWidget(widget, stretch)
        else:
            self.layout_.addWidget(widget, stretch, alignment)
        return widget


class SectionHeader(QWidget):
    """Section title with an optional subtitle."""

    def __init__(self, title: str, subtitle: str = "", parent=None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 6, 0, 2)
        layout.setSpacing(2)
        layout.addWidget(label(title, "SectionTitle"))
        if subtitle:
            layout.addWidget(label(subtitle, "Muted"))


# ----------------------------------------------------------------- formulas
class MathView(QWidget):
    """Displays a LaTeX formula; shrinks proportionally when space is short."""

    def __init__(self, latex: str, size: float = 15.0, color: str = Colors.TEXT,
                 align: Qt.AlignmentFlag = Qt.AlignmentFlag.AlignCenter, parent=None) -> None:
        super().__init__(parent)
        self.latex = latex
        self._align = align
        try:
            png = render_latex_png(latex, size, color, 96 * RENDER_SCALE)
            self._pixmap = QPixmap.fromImage(QImage.fromData(png))
        except ValueError:
            # Should never happen (all formulas are tested) – fall back to raw text.
            self._pixmap = QPixmap()
            self._fallback = latex
        self._natural = QSize(
            max(1, self._pixmap.width() // RENDER_SCALE), max(1, self._pixmap.height() // RENDER_SCALE)
        )
        policy = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        policy.setHeightForWidth(True)
        self.setSizePolicy(policy)
        self.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.setToolTip(latex)

    def sizeHint(self) -> QSize:
        return self._natural

    def minimumSizeHint(self) -> QSize:
        return QSize(min(self._natural.width(), 80), min(self._natural.height(), 18))

    def hasHeightForWidth(self) -> bool:
        return True

    def heightForWidth(self, width: int) -> int:
        scale = min(1.0, width / self._natural.width())
        return max(1, int(self._natural.height() * scale))

    def paintEvent(self, _event) -> None:
        if self._pixmap.isNull():
            painter = QPainter(self)
            painter.setPen(QColor(Colors.TEXT))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, getattr(self, "_fallback", ""))
            return
        scale = min(1.0, self.width() / self._natural.width(), self.height() / self._natural.height())
        w, h = self._natural.width() * scale, self._natural.height() * scale
        if self._align & Qt.AlignmentFlag.AlignLeft:
            x = 0.0
        elif self._align & Qt.AlignmentFlag.AlignRight:
            x = self.width() - w
        else:
            x = (self.width() - w) / 2
        y = (self.height() - h) / 2
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.drawPixmap(QRectF(x, y, w, h), self._pixmap, QRectF(self._pixmap.rect()))


class FormulaBox(QFrame):
    """Dark inset box containing one or more formulas stacked vertically."""

    def __init__(self, formulas, size: float = 14.5, color: str = Colors.TEXT, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("FormulaBox")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(10)
        for latex in formulas:
            layout.addWidget(MathView(latex, size, color))


# --------------------------------------------------------------------- logo
def draw_logo(painter: QPainter, rect: QRectF) -> None:
    """Application logo: gradient tile + shaded area under a curve + integral sign."""
    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    radius = rect.width() * 0.24
    gradient = QLinearGradient(rect.topLeft(), rect.bottomRight())
    gradient.setColorAt(0.0, QColor(Colors.PRIMARY))
    gradient.setColorAt(1.0, QColor(Colors.ACCENT_DARK))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(gradient)
    painter.drawRoundedRect(rect, radius, radius)

    # A smooth hump (area under a curve) in the lower half of the tile
    w, h = rect.width(), rect.height()
    base_y = rect.top() + h * 0.80
    left, right = rect.left() + w * 0.16, rect.left() + w * 0.84
    path = QPainterPath(QPointF(left, base_y))
    path.cubicTo(QPointF(left + w * 0.18, rect.top() + h * 0.36),
                 QPointF(right - w * 0.18, rect.top() + h * 0.36),
                 QPointF(right, base_y))
    area = QPainterPath(path)
    area.closeSubpath()
    painter.setBrush(QColor(255, 255, 255, 70))
    painter.drawPath(area)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(QColor(255, 255, 255, 230), max(1.0, w * 0.045), Qt.PenStyle.SolidLine,
                        Qt.PenCapStyle.RoundCap))
    painter.drawPath(path)
    painter.setPen(QPen(QColor(255, 255, 255, 200), max(1.0, w * 0.03)))
    painter.drawLine(QPointF(rect.left() + w * 0.10, base_y), QPointF(rect.right() - w * 0.10, base_y))

    # Integral sign
    font = QFont("Cambria Math")
    font.setPixelSize(max(8, int(h * 0.62)))
    font.setItalic(True)
    painter.setFont(font)
    painter.setPen(QColor(255, 255, 255))
    painter.drawText(rect.adjusted(0, -h * 0.12, 0, -h * 0.12), Qt.AlignmentFlag.AlignCenter, "∫")
    painter.restore()


def logo_image(size: int) -> QImage:
    image = QImage(size, size, QImage.Format.Format_ARGB32)
    image.fill(Qt.GlobalColor.transparent)
    painter = QPainter(image)
    draw_logo(painter, QRectF(0, 0, size, size))
    painter.end()
    return image


def app_icon() -> QIcon:
    icon = QIcon()
    for size in (16, 24, 32, 48, 64, 128, 256):
        icon.addPixmap(QPixmap.fromImage(logo_image(size)))
    return icon


class LogoWidget(QWidget):
    def __init__(self, size: int = 44, parent=None) -> None:
        super().__init__(parent)
        self.setFixedSize(size, size)

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        draw_logo(painter, QRectF(self.rect()))


# ----------------------------------------------------------- composite rows
def badge(text: str, name: str = "Badge") -> QLabel:
    widget = QLabel(text)
    widget.setObjectName(name)
    widget.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)
    return widget


def hbox(*widgets, spacing: int = 10, stretch_at: int | None = None) -> QHBoxLayout:
    layout = QHBoxLayout()
    layout.setSpacing(spacing)
    layout.setContentsMargins(0, 0, 0, 0)
    for index, widget in enumerate(widgets):
        if stretch_at == index:
            layout.addStretch(1)
        if isinstance(widget, QWidget):
            layout.addWidget(widget)
        else:
            layout.addLayout(widget)
    if stretch_at is not None and stretch_at >= len(widgets):
        layout.addStretch(1)
    return layout
