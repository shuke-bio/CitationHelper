"""截「关于」窗口，浅色 + 深色各一张。"""
from __future__ import annotations

import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtGui import QFont, QFontDatabase
from PySide6.QtWidgets import QApplication

from ui.about_dialog import AboutDialog
from ui.theme import build_qss

APP = QApplication(sys.argv)
for _f in (r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\msyhbd.ttc"):
    _id = QFontDatabase.addApplicationFont(_f)
    if _id >= 0:
        _fams = QFontDatabase.applicationFontFamilies(_id)
        if _fams:
            APP.setFont(QFont(_fams[0], 9))
            break

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = os.path.join(ROOT, "assets", "check_white.png")

for mode in ("light", "dark"):
    APP.setStyleSheet(build_qss(mode, CHECK))
    dlg = AboutDialog(None, "1.4", mode)
    dlg.resize(620, 660)
    dlg.show()
    APP.processEvents()
    out = os.path.join(ROOT, "tests", f"ui_about_{mode}.png")
    dlg.grab().save(out)
    print("已生成", out, os.path.getsize(out), "字节")
