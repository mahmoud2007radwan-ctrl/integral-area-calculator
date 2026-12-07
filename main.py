"""Integral Area Calculator – entry point.

Run from source:      python main.py
Build the EXE:        pyinstaller IntegralAreaCalculator.spec
"""
from __future__ import annotations

import os
import sys

os.environ.setdefault("QT_API", "pyside6")  # make Matplotlib use PySide6


def _create_application():
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QFont
    from PySide6.QtWidgets import QApplication

    from app.config import APP_NAME_EN, APP_VERSION, ORGANIZATION
    from resources.styles.theme import Fonts, build_stylesheet

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME_EN)
    app.setApplicationVersion(APP_VERSION)
    app.setOrganizationName(ORGANIZATION)
    app.setLayoutDirection(Qt.LayoutDirection.RightToLeft)  # Arabic interface
    app.setStyle("Fusion")
    font = QFont(Fonts.FAMILY, Fonts.BASE_SIZE)
    font.setFamilies(list(Fonts.FALLBACKS))
    app.setFont(font)
    app.setStyleSheet(build_stylesheet())
    return app


def _create_splash():
    """A painted splash screen shown while SymPy and Matplotlib are imported."""
    from PySide6.QtCore import QRectF, Qt
    from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPixmap
    from PySide6.QtWidgets import QSplashScreen

    from app.config import APP_NAME_AR, APP_NAME_EN
    from app.widgets import draw_logo
    from resources.styles.theme import Colors

    ratio = 2
    width, height = 520, 300
    pixmap = QPixmap(width * ratio, height * ratio)
    pixmap.setDevicePixelRatio(ratio)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    gradient = QLinearGradient(0, 0, width, height)
    gradient.setColorAt(0, QColor("#2A1E6B"))
    gradient.setColorAt(0.6, QColor(Colors.BG))
    gradient.setColorAt(1, QColor("#0C3A52"))
    painter.setBrush(gradient)
    painter.setPen(QColor(Colors.BORDER_STRONG))
    painter.drawRoundedRect(QRectF(0.5, 0.5, width - 1, height - 1), 22, 22)
    draw_logo(painter, QRectF(width / 2 - 42, 40, 84, 84))
    painter.setPen(QColor(Colors.TEXT))
    painter.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
    painter.drawText(QRectF(0, 140, width, 44), Qt.AlignmentFlag.AlignCenter, APP_NAME_AR)
    painter.setPen(QColor(Colors.ACCENT))
    painter.setFont(QFont("Segoe UI", 11))
    painter.drawText(QRectF(0, 184, width, 26), Qt.AlignmentFlag.AlignCenter, APP_NAME_EN)
    painter.setPen(QColor(Colors.TEXT_MUTED))
    painter.setFont(QFont("Segoe UI", 9))
    painter.drawText(QRectF(0, 240, width, 24), Qt.AlignmentFlag.AlignCenter, "جارٍ تحميل المحرّك الرياضي…")
    painter.end()
    splash = QSplashScreen(pixmap)
    splash.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
    return splash


def main() -> int:
    app = _create_application()

    from app.error_handling import install_exception_hook, show_error
    from app.widgets import app_icon

    install_exception_hook()
    app.setWindowIcon(app_icon())

    if "--self-test" in sys.argv:
        from app.self_test import run_self_test

        return run_self_test(app)

    splash = _create_splash()
    splash.show()
    app.processEvents()

    try:
        from app.main_window import MainWindow  # heavy imports (SymPy, Matplotlib) happen here

        window = MainWindow()
    except Exception as exc:  # noqa: BLE001 - last line of defence at start-up
        import traceback

        splash.close()
        show_error(None, "تعذّر تشغيل التطبيق", f"حدث خطأ أثناء التشغيل:\n{exc}", traceback.format_exc())
        return 1

    window.show()
    splash.finish(window)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
