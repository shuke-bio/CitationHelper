"""生成用于文档/商店页的干净截图（不触发状态提示）。"""
from __future__ import annotations

import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtGui import QFont, QFontDatabase
from PySide6.QtWidgets import QApplication

from core.models import Author, Reference
from ui.main_window import MainWindow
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
APP.setStyleSheet(build_qss("light", os.path.join(ROOT, "assets", "check_white.png")))


def refs() -> list[Reference]:
    return [
        Reference(title="Genome-wide association study reveals the genetic basis of salt tolerance in rice",
                  authors=[Author("Zhang", "Y."), Author("Li", "H."), Author("Wang", "J."),
                           Author("Chen", "M.")],
                  journal="Plant Physiology", journal_abbr="Plant Physiol",
                  year="2023", volume="191", issue="3", page_first="1201", page_last="1215",
                  doi="10.1104/pp.22.01234", confidence="high"),
        Reference(title="水稻萌发期耐盐性全基因组关联分析",
                  authors=[Author("张三"), Author("李四"), Author("王五")],
                  journal="作物学报", year="2022", volume="48", issue="6",
                  page_first="1123", page_last="1134", language="zh", confidence="medium"),
        Reference(title="OsNHX1 improves salt tolerance by regulating ion homeostasis in rice",
                  authors=[Author("Smith", "John A."), Author("Jones", "Barbara")],
                  journal="New Phytologist", journal_abbr="New Phytol",
                  year="2021", volume="229", issue="1", page_first="88", page_last="102",
                  doi="10.1111/nph.17001", confidence="high"),
    ]


w = MainWindow()
w.resize(1360, 880)
w.show()
APP.processEvents()

w.refs = refs()
for r in w.refs:
    w.uid_seq += 1
    r.uid = f"r{w.uid_seq}"
w._rebuild_list()
w._refresh_preview()
APP.processEvents()

out = os.path.join(ROOT, "assets", "screenshot.png")
w.grab().save(out)
print("截图已生成：", out, os.path.getsize(out), "字节")
