"""本轮修复验证：标签去重 / docx 导出 / 对话框背景 / 中文按钮。

刻意先把 Application palette 设成深色，模拟用户 Windows 深色模式，
只有 QSS 真正作用到 QDialog 才算修好。
"""
from __future__ import annotations

import os
import sys
import tempfile

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtCore import Qt, QLibraryInfo, QTranslator
from PySide6.QtGui import QColor, QFont, QFontDatabase, QPalette
from PySide6.QtWidgets import QApplication, QListWidgetItem, QMenu, QMessageBox

from core.models import Author, Reference
from ui.main_window import MainWindow

APP = QApplication(sys.argv)

_tr = QTranslator(APP)
if _tr.load("qtbase_zh_CN", QLibraryInfo.path(QLibraryInfo.TranslationsPath)):
    APP.installTranslator(_tr)
    print("Qt 中文翻译已加载")
else:
    print("!! Qt 中文翻译加载失败")

for _f in (r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\msyhbd.ttc"):
    _id = QFontDatabase.addApplicationFont(_f)
    if _id >= 0:
        _fams = QFontDatabase.applicationFontFamilies(_id)
        if _fams:
            APP.setFont(QFont(_fams[0], 9))
            break

# 模拟系统深色模式：如果 QSS 没盖住，对话框就会是黑底
_p = QPalette()
_p.setColor(QPalette.Window, QColor("#1e1e1e"))
_p.setColor(QPalette.WindowText, QColor("#dcdcdc"))
_p.setColor(QPalette.Base, QColor("#252526"))
_p.setColor(QPalette.Text, QColor("#dcdcdc"))
_p.setColor(QPalette.Button, QColor("#2d2d30"))
_p.setColor(QPalette.ButtonText, QColor("#dcdcdc"))
APP.setPalette(_p)


def sample_refs():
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
    ]


def tok(tag: str) -> dict:
    return {"tag": tag, "lead": "", "prefix": "", "suffix": ""}


def count_tag(w: MainWindow, tags) -> int:
    if isinstance(tags, str):
        tags = (tags,)
    n = 0
    for i in range(w.flow.count()):
        if (w.flow.item(i).data(Qt.UserRole) or {}).get("tag") in tags:
            n += 1
    return n


def main():
    w = MainWindow()
    w.resize(1320, 860)
    w.show()
    APP.processEvents()

    AUTHOR_TAGS = ("authors", "authors_3", "authors_10", "authors_n",
                   "author_first", "author_last")

    print("=== 1. 标签重复 ===")
    print("模板初始 flow：", w.flow.count(), "个标签；作者标签", count_tag(w, AUTHOR_TAGS), "个")

    it = QListWidgetItem("作者（全部）")
    it.setData(Qt.UserRole, tok("authors"))
    for _ in range(7):
        w._add_tag_from_lib(it)
    print("连点 7 次「作者（全部）」 -> flow", w.flow.count(),
          "个；authors 出现", count_tag(w, "authors"), "次（应为 1）")

    it3 = QListWidgetItem("作者（前 3 位）")
    it3.setData(Qt.UserRole, tok("authors_3"))
    w._add_tag_from_lib(it3)
    print("改为「前 3 位」 -> 作者标签共", count_tag(w, AUTHOR_TAGS), "个（应为 1）")

    ity = QListWidgetItem("年份")
    ity.setData(Qt.UserRole, tok("year"))
    for _ in range(4):
        w._add_tag_from_lib(ity)
    print("连点 4 次「年份」 -> year 出现", count_tag(w, "year"), "次（应为 1）")

    print("=== 2. 渲染不重复 ===")
    w.refs = sample_refs()
    for r in w.refs:
        w.uid_seq += 1
        r.uid = f"r{w.uid_seq}"
    w._rebuild_list()
    w._refresh_preview()
    lines = w._render_lines()
    txt = "\n".join(lines)
    first = txt.split("\n")[0]
    print("首条结果：", first[:110])
    print("作者串出现次数（'Zhang'）：", first.count("Zhang"), "（应为 1）")

    print("=== 3. docx 导出 ===")
    from core.docxexport import to_docx
    path = os.path.join(tempfile.gettempdir(), "refs_test.docx")
    to_docx(path, lines)
    print("文件存在：", os.path.exists(path), "| 大小：", os.path.getsize(path), "字节")
    from docx import Document
    d = Document(path)
    ps = [p for p in d.paragraphs if p.text.strip()]
    print("非空段落数：", len(ps), "（应等于", len(lines), "）")
    print("含斜体 run：", any(r.italic for p in d.paragraphs for r in p.runs))
    print("首段文本：", ps[0].text[:80])

    print("=== 4. 对话框背景（系统深色下） ===")
    from ui.edit_dialog import EditDialog
    dlg = EditDialog(w.refs[0], w)
    dlg.resize(720, 640)
    dlg.show()
    APP.processEvents()
    img = dlg.grab().toImage()
    print("EditDialog 角像素：", img.pixelColor(6, 6).name(),
          "| 中部像素：", img.pixelColor(img.width() // 2, 60).name())

    mb = QMessageBox(QMessageBox.Information, "使用说明",
                     "这是测试文本。\n第二行内容。", QMessageBox.Ok, w)
    mb.show()
    APP.processEvents()
    mi = mb.grab().toImage()
    print("QMessageBox 角像素：", mi.pixelColor(4, 4).name(),
          "| 按钮文字：", [b.text() for b in mb.buttons()])
    mb.close()
    dlg.close()

    print("=== 5. 导出菜单样式 ===")
    menu_shot = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui_export_menu.png")
    menu = QMenu(w)
    for _t in ("导出为 Word（.docx）", "导出为 TXT",
               "导出为 RTF（Word 可开）", "导出为 HTML"):
        menu.addAction(_t)
    menu.show()
    APP.processEvents()
    menu.grab().save(menu_shot)
    print("菜单项：", [a.text() for a in menu.actions()])
    menu.close()

    shot = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui_fixed_light.png")
    w.grab().save(shot)
    print("主界面截图：", shot)


if __name__ == "__main__":
    main()
