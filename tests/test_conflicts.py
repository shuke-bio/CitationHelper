"""复现用户截图场景：往模板里乱点一堆同义标签，验证互斥与渲染结果。"""
from __future__ import annotations

import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QFontDatabase
from PySide6.QtWidgets import QApplication, QListWidgetItem

from core.models import Author, Reference
from core.tags import TAG_MAP
from ui.main_window import MainWindow

APP = QApplication(sys.argv)
for _f in (r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\msyhbd.ttc"):
    _id = QFontDatabase.addApplicationFont(_f)
    if _id >= 0:
        _fams = QFontDatabase.applicationFontFamilies(_id)
        if _fams:
            APP.setFont(QFont(_fams[0], 9))
            break


def add(w: MainWindow, tag_id: str):
    it = QListWidgetItem(TAG_MAP[tag_id].label if tag_id in TAG_MAP else tag_id)
    it.setData(Qt.UserRole, {"tag": tag_id, "lead": "", "prefix": "", "suffix": ""})
    w._add_tag_from_lib(it)


def dump(w: MainWindow) -> str:
    names = []
    for i in range(w.flow.count()):
        tok = w.flow.item(i).data(Qt.UserRole) or {}
        tid = tok.get("tag", "")
        t = TAG_MAP.get(tid)
        names.append(t.label if t else (tok.get("text") or tid))
    return f"[{len(names)}] " + " | ".join(names)


def rice_ref() -> Reference:
    return Reference(
        title="Multi-omics Analysis Reveals the Hormonal Basis of Differential Response to "
              "Nighttime Heat Temperature Between Superior and Inferior Rice Grains",
        authors=[Author("Fang", "H."), Author("Meng", "X."), Author("Tang", "B."),
                 Author("Zhang", "H."), Author("Ma", "Y."), Author("Xu", "Z."),
                 Author("Xu", "B."), Author("Li", "X."), Author("Wang", "B."),
                 Author("Cao", "Y."), Author("Chen", "L.")],
        journal="Rice", journal_abbr="Rice", year="2026", month="12",
        volume="19", issue="1", page_first="27", page_last="27",
        publisher="Springer Science and Business Media LLC", confidence="high")


def cn_ref() -> Reference:
    return Reference(title="水稻萌发期耐盐性全基因组关联分析",
                     authors=[Author("张三"), Author("李四"), Author("王五")],
                     journal="作物学报", journal_abbr="作物学报",
                     year="2022", month="6", volume="48", issue="6",
                     page_first="1123", page_last="1134", language="zh",
                     confidence="medium")


def main():
    w = MainWindow()
    print("模板原始：", dump(w))

    # 用户在标签库里逐个点的那些
    for t in ("title_en", "journal", "month", "day", "date", "date_cn",
              "volume_or_year", "issue", "volume_issue", "page_first",
              "page_last", "article_number", "publisher", "place", "dot"):
        if t in TAG_MAP:
            add(w, t)
    print("乱点之后：", dump(w))

    w.refs = [rice_ref(), cn_ref()]
    for r in w.refs:
        w.uid_seq += 1
        r.uid = f"r{w.uid_seq}"
    w._rebuild_list()
    w._refresh_preview()
    lines = w._render_lines()
    print("\n=== 渲染结果 ===")
    for line in lines:
        print("•", line)

    print("\n=== 自查 ===")
    for line in lines:
        title = ("Multi-omics Analysis Reveals the Hormonal Basis" in line,
                 "水稻萌发期耐盐性" in line)
        if title[0]:
            print("英文题目出现次数：", line.count("Multi-omics Analysis Reveals"))
            print("Rice 出现次数：", line.count("Rice"))
            print("27 出现次数：", line.count("27"))
        if title[1]:
            print("中文题目出现次数：", line.count("水稻萌发期耐盐性全基因组关联分析"))
            print("作物学报 出现次数：", line.count("作物学报"))

    w.resize(1360, 880)
    w.show()
    APP.processEvents()
    shot = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui_conflict_fixed.png")
    w.grab().save(shot)
    print("截图：", shot)


if __name__ == "__main__":
    main()
