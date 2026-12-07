"""Interactive Matplotlib canvas: animated drawing, hover read-out, zoom and pan."""
from __future__ import annotations

import time

import numpy as np
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from matplotlib.text import Text
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import QFileDialog, QLabel, QStackedWidget, QVBoxLayout, QWidget

from visualization.graph_engine import GraphEngine, GraphInfo, GraphTheme

from .widgets import button, hbox, label


def _ease_out(t: float) -> float:
    return 1 - (1 - t) ** 3


def _window(p: float, start: float, length: float) -> float:
    return min(1.0, max(0.0, (p - start) / length))


class GraphWidget(QWidget):
    """Placeholder until a graph is requested, then an interactive animated canvas."""

    ANIMATION_SECONDS = 1.4
    hover_text = Signal(str)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.figure = Figure(figsize=(7, 5), facecolor=GraphTheme.dark().figure_bg)
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.canvas.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.canvas.setMinimumSize(360, 300)
        self.engine = GraphEngine(self.figure, GraphTheme.dark())
        self.info: GraphInfo | None = None
        self._markers = []
        self._pan_origin = None

        self._timer = QTimer(self)
        self._timer.setInterval(16)
        self._timer.timeout.connect(self._tick)

        placeholder = QWidget()
        placeholder_layout = QVBoxLayout(placeholder)
        placeholder_layout.addStretch(1)
        icon = QLabel("📈")
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon.setStyleSheet("font-size: 46pt;")
        placeholder_layout.addWidget(icon)
        hint = label("اضغط «عرض الرسم» لرسم المنحنى وتظليل المساحة المطلوبة", "Muted")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        placeholder_layout.addWidget(hint)
        placeholder_layout.addStretch(1)

        self.stack = QStackedWidget()
        self.stack.addWidget(placeholder)
        self.stack.addWidget(self.canvas)

        self.readout = label("حرّك المؤشر فوق الرسم لقراءة الإحداثيات", "Muted", wrap=False)
        self.readout.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.zoom_in_btn = button("＋", "ghost", "تكبير")
        self.zoom_out_btn = button("－", "ghost", "تصغير")
        self.home_btn = button("⟲", "ghost", "إعادة ضبط العرض")
        self.save_btn = button("حفظ صورة", "ghost", "حفظ الرسم كصورة PNG")
        for widget in (self.zoom_in_btn, self.zoom_out_btn, self.home_btn):
            widget.setFixedWidth(42)
        self.zoom_in_btn.clicked.connect(lambda: self.zoom(1 / 1.25))
        self.zoom_out_btn.clicked.connect(lambda: self.zoom(1.25))
        self.home_btn.clicked.connect(self.home)
        self.save_btn.clicked.connect(self.save_image)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        layout.addWidget(self.stack, 1)
        layout.addLayout(hbox(self.readout, self.zoom_in_btn, self.zoom_out_btn, self.home_btn,
                              self.save_btn, spacing=6, stretch_at=1))

        self.canvas.mpl_connect("motion_notify_event", self._on_move)
        self.canvas.mpl_connect("axes_leave_event", self._on_leave)
        self.canvas.mpl_connect("scroll_event", self._on_scroll)
        self.canvas.mpl_connect("button_press_event", self._on_press)
        self.canvas.mpl_connect("button_release_event", self._on_release)
        self._set_tools_enabled(False)

    # ---------------------------------------------------------------- state
    @property
    def has_graph(self) -> bool:
        return self.info is not None

    def _set_tools_enabled(self, enabled: bool) -> None:
        for widget in (self.zoom_in_btn, self.zoom_out_btn, self.home_btn, self.save_btn):
            widget.setEnabled(enabled)

    def show_graph(self, problem, solution) -> None:
        """Render the problem's graph and play the drawing animation."""
        self._timer.stop()
        self.info = self.engine.render(problem, solution)
        ax = self.info.ax
        self._markers = []
        for _, _, color in self.info.curves:
            (marker,) = ax.plot([], [], "o", markersize=8, color=color, markeredgecolor="white",
                                markeredgewidth=1.5, zorder=12, gid="hover")
            self._markers.append(marker)
        self.stack.setCurrentWidget(self.canvas)
        self._set_tools_enabled(True)
        self._prepare_animation()
        self._started = time.perf_counter()
        self._timer.start()

    def reset(self) -> None:
        self._timer.stop()
        self.info = None
        self._markers = []
        self.figure.clear()
        self.canvas.draw_idle()
        self.stack.setCurrentIndex(0)
        self.readout.setText("حرّك المؤشر فوق الرسم لقراءة الإحداثيات")
        self._set_tools_enabled(False)

    # ------------------------------------------------------------ animation
    def _prepare_animation(self) -> None:
        ax = self.info.ax
        self._curves = []
        self._fading = []
        for artist in ax.get_children():
            gid = artist.get_gid() if hasattr(artist, "get_gid") else None
            if gid == "curve":
                xs, ys = artist.get_data()
                self._curves.append((artist, np.asarray(xs), np.asarray(ys)))
                artist.set_data([], [])
            elif gid in ("region", "label"):
                alpha = artist.get_alpha()
                box = artist.get_bbox_patch() if isinstance(artist, Text) else None
                box_alpha = box.get_alpha() if box is not None else None
                self._fading.append((artist, gid, 1.0 if alpha is None else alpha, box,
                                     1.0 if box_alpha is None else box_alpha))
                self._apply_alpha(artist, box, 0.0, 0.0)
        legend = ax.get_legend()
        if legend is not None:
            legend.set_visible(False)
        self.canvas.draw_idle()

    @staticmethod
    def _apply_alpha(artist, box, alpha: float, box_alpha: float) -> None:
        artist.set_alpha(alpha)
        if box is not None:
            box.set_alpha(box_alpha)

    def _tick(self) -> None:
        if self.info is None:
            self._timer.stop()
            return
        p = min(1.0, (time.perf_counter() - self._started) / self.ANIMATION_SECONDS)
        reveal = _ease_out(_window(p, 0.0, 0.55))
        for line, xs, ys in self._curves:
            count = max(2, int(len(xs) * reveal))
            line.set_data(xs[:count], ys[:count])
        region_fade = _ease_out(_window(p, 0.45, 0.30))
        label_fade = _ease_out(_window(p, 0.70, 0.30))
        for artist, gid, alpha, box, box_alpha in self._fading:
            fade = region_fade if gid == "region" else label_fade
            self._apply_alpha(artist, box, alpha * fade, box_alpha * fade)
        if p >= 1.0:
            self._timer.stop()
            legend = self.info.ax.get_legend()
            if legend is not None:
                legend.set_visible(True)
        self.canvas.draw_idle()

    # ---------------------------------------------------------- interaction
    def _on_move(self, event) -> None:
        if self.info is None or event.inaxes is not self.info.ax or event.xdata is None:
            return
        if self._pan_origin is not None:
            self._pan(event)
            return
        x = float(event.xdata)
        parts = [f"x = {x:.3f}"]
        for (name, fn, _), marker in zip(self.info.curves, self._markers):
            y = float(fn(np.array([x]))[0])
            parts.append(f"{name} = {y:.3f}")
            if not self._timer.isActive():
                marker.set_data([x], [y])
        self.readout.setText("    |    ".join(parts))
        if not self._timer.isActive():
            self.canvas.draw_idle()

    def _on_leave(self, _event) -> None:
        for marker in self._markers:
            marker.set_data([], [])
        if self.info is not None and not self._timer.isActive():
            self.canvas.draw_idle()

    def _on_scroll(self, event) -> None:
        if self.info is None or event.inaxes is not self.info.ax:
            return
        self.zoom(1 / 1.15 if event.button == "up" else 1.15, (event.xdata, event.ydata))

    def _on_press(self, event) -> None:
        if self.info is None or event.inaxes is not self.info.ax:
            return
        if event.dblclick:
            self.home()
        elif event.button == 1:
            self._pan_origin = (event.x, event.y, self.info.ax.get_xlim(), self.info.ax.get_ylim())
            self.canvas.setCursor(Qt.CursorShape.ClosedHandCursor)

    def _on_release(self, _event) -> None:
        self._pan_origin = None
        self.canvas.unsetCursor()

    def _pan(self, event) -> None:
        x0, y0, (xl0, xl1), (yl0, yl1) = self._pan_origin
        bbox = self.info.ax.bbox
        dx = (event.x - x0) * (xl1 - xl0) / bbox.width
        dy = (event.y - y0) * (yl1 - yl0) / bbox.height
        self.info.ax.set_xlim(xl0 - dx, xl1 - dx)
        self.info.ax.set_ylim(yl0 - dy, yl1 - dy)
        self.canvas.draw_idle()

    def zoom(self, factor: float, center=None) -> None:
        if self.info is None:
            return
        ax = self.info.ax
        (x0, x1), (y0, y1) = ax.get_xlim(), ax.get_ylim()
        cx, cy = center if center and center[0] is not None else ((x0 + x1) / 2, (y0 + y1) / 2)
        ax.set_xlim(cx - (cx - x0) * factor, cx + (x1 - cx) * factor)
        ax.set_ylim(cy - (cy - y0) * factor, cy + (y1 - cy) * factor)
        self.canvas.draw_idle()

    def home(self) -> None:
        if self.info is None:
            return
        self.info.ax.set_xlim(*self.info.home_xlim)
        self.info.ax.set_ylim(*self.info.home_ylim)
        self.canvas.draw_idle()

    def save_image(self) -> None:
        if self.info is None:
            return
        path, _ = QFileDialog.getSaveFileName(self, "حفظ الرسم", "graph.png", "PNG (*.png)")
        if path:
            self.figure.savefig(path, dpi=200, facecolor=self.figure.get_facecolor())

