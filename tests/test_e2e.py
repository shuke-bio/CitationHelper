"""端到端：真实 PDF 拖入 → 解析 → 列表 → 预览。"""
from __future__ import annotations

import glob
import os
import sys
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtGui import QFont, QFontDatabase
from PySide6.QtWidgets import QApplication

from ui.main_window import MainWindow

APP = QApplication(sys.argv)
for f in (r"C:\Windows\Fonts\msyh.ttc",):
    i = QFontDatabase.addApplicationFont(f)
    fams = QFontDatabase.applicationFontFamilies(i)
    if fams:
        APP.setFont(QFont(fams[0], 9))

PDF_DIR = r"C:\Users\86182\Desktop\doubao创作\本地文献库\一区文献库"


def wait_worker(w, timeout=180):
    t0 = time.time()
    while w.worker and w.worker.isRunning():
        APP.processEvents()
        time.sleep(0.05)
        if time.time() - t0 > timeout:
            return False
    APP.processEvents()
    return True


def main():
    pdfs = sorted(glob.glob(os.path.join(PDF_DIR, "**", "*.pdf"), recursive=True))
    print("本地 PDF 总数:", len(pdfs))
    sample = pdfs[:8]
    for p in sample:
        print("  -", os.path.basename(p)[:70])

    w = MainWindow()
    w.show()
    APP.processEvents()

    w.on_files(sample)
    ok = wait_worker(w)
    print("worker 完成:", ok)
    print("导入条数:", len(w.refs))
    print("列表行数:", w.list.count())
    print("状态栏:", w.status.text())

    for i, r in enumerate(w.refs, 1):
        print(f"[{i}] conf={r.confidence} doi={r.doi[:28]:28s} "
              f"auth={len(r.authors):2d} year={r.year} vol={r.volume} "
              f"pages={r.pages} | {(r.title or '')[:46]}")

    print("\n--- 预览（Plant Cell 模板）---")
    print(w.preview.toPlainText()[:900])

    # 切换到中文模板
    tid = "cn-acta-agronomica"
    if w.lib.get(tid):
        w._select_template(tid)
        APP.processEvents()
        print("\n--- 预览（作物学报模板）---")
        print(w.preview.toPlainText()[:600])

    # GB/T 7714
    tid2 = "gb-t-7714-2015"
    cands = [t["id"] for t in w.lib.items if "7714" in t["id"] or "7714" in t.get("name", "")]
    if cands:
        w._select_template(cands[0])
        APP.processEvents()
        print("\n--- 预览（GB/T 7714）---")
        print(w.preview.toPlainText()[:600])

    print("\n模板总数:", len(w.lib.items))
    print("编排标签数:", w.flow.count())


if __name__ == "__main__":
    main()
