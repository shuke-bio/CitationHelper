"""生成勾选标记 assets/check_white.png（QSS 的 url(data:) 不被 Qt 解析，只能用真实文件）。"""
from __future__ import annotations

import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QGuiApplication, QImage, QPainter, QPen

APP = QGuiApplication(sys.argv)

img = QImage(40, 40, QImage.Format_ARGB32)
img.fill(Qt.transparent)
p = QPainter(img)
p.setRenderHint(QPainter.Antialiasing, True)
pen = QPen(QColor("#FFFFFF"))
pen.setWidthF(7.5)
pen.setCapStyle(Qt.RoundCap)
pen.setJoinStyle(Qt.RoundJoin)
p.setPen(pen)
p.drawLine(9, 21, 17, 30)
p.drawLine(17, 30, 31, 11)
p.end()

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = os.path.join(root, "assets", "check_white.png")
img.save(out)
print("已生成", out, os.path.getsize(out), "字节")
