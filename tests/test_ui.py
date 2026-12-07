"""界面冒烟测试：离屏启动、注入数据、截图。"""
from __future__ import annotations

import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtGui import QFont, QFontDatabase
from PySide6.QtWidgets import QApplication, QDialog

from core.models import Author, Reference
from ui.main_window import MainWindow

APP = QApplication(sys.argv)

# offscreen 平台读不到系统字体，手动加载以保证截图可读
for _f in (r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\msyhbd.ttc"):
    _id = QFontDatabase.addApplicationFont(_f)
    if _id >= 0:
        _fams = QFontDatabase.applicationFontFamilies(_id)
        if _fams:
            APP.setFont(QFont(_fams[0], 9))
            break


def sample_refs() -> list[Reference]:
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
                  page_first="1123", page_last="1134", doi="10.3724/SP.J.1006.2022.11023",
                  language="zh", confidence="medium"),
        Reference(title="OsNHX1 improves salt tolerance by regulating ion homeostasis",
                  authors=[Author("Smith", "John A."), Author("Jones", "Barbara")],
                  journal="New Phytologist", journal_abbr="New Phytol",
                  year="2021", volume="229", issue="1", page_first="88", page_last="102",
                  doi="10.1111/nph.17001", confidence="high"),
    ]


def shot(widget, path: str):
    widget.grab().save(path)


def main():
    w = MainWindow()
    w.resize(1320, 860)
    w.show()
    APP.processEvents()

    w.refs = sample_refs()
    for r in w.refs:
        w.uid_seq += 1
        r.uid = f"r{w.uid_seq}"
    w._rebuild_list()
    w._refresh_preview()
    APP.processEvents()

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)))
    shot(w, os.path.join(out, "ui_light.png"))

    w.theme_mode = "dark"
    w._apply_theme()
    APP.processEvents()
    print("DBG mode=", w.theme_mode,
          "| qss_has_dark=", "#0b0e14" in APP.styleSheet().lower(),
          "| qss_len=", len(APP.styleSheet()),
          "| preview_head=", w.preview.toPlainText()[:24].replace("\n", " "))
    _im = w.grab().toImage()
    print("PROBE size=", _im.width(), _im.height(),
          "corner=", _im.pixelColor(6, 6).name(),
          "card=", _im.pixelColor(60, 200).name())
    shot(w, os.path.join(out, "ui_dark.png"))
    w.grab().save(os.path.join(out, "ui_dark_grab.png"))

    # 切到中文期刊模板
    w.theme_mode = "light"
    w._apply_theme()
    if w.lib.get("cn-acta-agronomica"):
        w._select_template("cn-acta-agronomica")
        APP.processEvents()
        shot(w, os.path.join(out, "ui_cn.png"))

    # 打开编辑对话框（只构造，不 exec）
    ref = w.refs[-1]
    from ui.edit_dialog import EditDialog
    dlg = EditDialog(ref, w)
    dlg.resize(720, 640)
    dlg.show()
    APP.processEvents()
    shot(dlg, os.path.join(out, "ui_edit.png"))
    dlg.close()

    print("OK 截图已生成")
    print("模板数：", len(w.lib.items))
    print("编排标签数：", w.flow.count())
    print("预览字符数：", len(w.preview.toPlainText()))


if __name__ == "__main__":
    main()
