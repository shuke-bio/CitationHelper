"""生成一份示例 docx，方便直接查看导出效果。"""
from __future__ import annotations

import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtGui import QFont, QFontDatabase
from PySide6.QtWidgets import QApplication

from core.docxexport import to_docx
from core.models import Author, Reference
from ui.main_window import MainWindow

APP = QApplication(sys.argv)
for _f in (r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\msyhbd.ttc"):
    _id = QFontDatabase.addApplicationFont(_f)
    if _id >= 0:
        _fams = QFontDatabase.applicationFontFamilies(_id)
        if _fams:
            APP.setFont(QFont(_fams[0], 9))
            break

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REFS = [
    Reference(title="Genome-wide association study reveals the genetic basis of salt tolerance in rice",
              authors=[Author("Zhang", "Y."), Author("Li", "H."), Author("Wang", "J."),
                       Author("Chen", "M.")],
              journal="Plant Physiology", journal_abbr="Plant Physiol",
              year="2023", volume="191", issue="3", page_first="1201", page_last="1215",
              doi="10.1104/pp.22.01234", confidence="high"),
    Reference(title="OsNHX1 improves salt tolerance by regulating ion homeostasis in rice",
              authors=[Author("Smith", "John A."), Author("Jones", "Barbara")],
              journal="New Phytologist", journal_abbr="New Phytol",
              year="2021", volume="229", issue="1", page_first="88", page_last="102",
              doi="10.1111/nph.17001", confidence="high"),
    Reference(title="Revisiting the role of reactive oxygen species in plant salt stress signalling",
              authors=[Author("Miller", "G."), Author("Suzuki", "N."), Author("Ciftci-Yilmaz", "S."),
                       Author("Mittler", "R.")],
              journal="Plant, Cell & Environment", journal_abbr="Plant Cell Environ",
              year="2010", volume="33", issue="4", page_first="453", page_last="467",
              doi="10.1111/j.1365-3040.2009.02041.x", confidence="high"),
]


def main():
    w = MainWindow()
    w.refs = [r for r in REFS]
    for r in w.refs:
        w.uid_seq += 1
        r.uid = f"r{w.uid_seq}"
    w._select_template("plant-cell")
    w._rebuild_list()
    w._refresh_preview()
    lines = w._render_lines()
    out = os.path.join(ROOT, "示例_PlantCell参考文献.docx")
    to_docx(out, lines)
    print("已生成", out, os.path.getsize(out), "字节")
    for line in lines:
        print("  ", line)


if __name__ == "__main__":
    main()
