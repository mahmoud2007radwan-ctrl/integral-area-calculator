"""Generates resources/icons/app.ico (the EXE icon) from the painted application logo.

Run from the project root:  python tools/make_icon.py
"""
from __future__ import annotations

import io
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


def main() -> int:
    from PIL import Image  # Pillow is installed together with Matplotlib
    from PySide6.QtCore import QBuffer, QIODevice
    from PySide6.QtWidgets import QApplication

    from app.widgets import logo_image

    app = QApplication(sys.argv)  # noqa: F841 - fonts and painting need an application
    buffer = QBuffer()
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    logo_image(256).save(buffer, "PNG")
    image = Image.open(io.BytesIO(bytes(buffer.data())))

    target = ROOT / "resources" / "icons"
    target.mkdir(parents=True, exist_ok=True)
    image.save(target / "app.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    image.save(target / "app.png")
    print(f"Icon written to {target / 'app.ico'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
