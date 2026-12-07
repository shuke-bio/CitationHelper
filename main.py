"""程序入口。"""
from __future__ import annotations

import os
import sys

# 让打包后的单文件 exe 也能找到 data 目录
if getattr(sys, "frozen", False):
    os.environ.setdefault("QT_ENABLE_HIGHDPI_SCALING", "1")

from PySide6.QtCore import QLibraryInfo, QTimer, QTranslator
from PySide6.QtGui import QFont, QIcon
from PySide6.QtWidgets import QApplication

from ui.main_window import MainWindow, APP_NAME
from ui.theme import build_qss
from core.paths import resource_path


def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setOrganizationName("CiteForge")
    app.setStyle("Fusion")
    app.setFont(QFont("Microsoft YaHei UI", 9))

    # Qt 自带翻译：把对话框的 OK / Cancel 变成「确定 / 取消」
    tr = QTranslator(app)
    if tr.load("qtbase_zh_CN", QLibraryInfo.path(QLibraryInfo.TranslationsPath)):
        app.installTranslator(tr)

    # 样式表设在 app 级，QDialog / QMessageBox 才会跟着走
    app.setStyleSheet(build_qss("light", resource_path(os.path.join("assets", "check_white.png"))))

    icon = QIcon()
    for _s in (16, 24, 32, 48, 64, 128, 256):
        _p = resource_path(os.path.join("assets", f"app_{_s}.png"))
        if os.path.exists(_p):
            icon.addFile(_p)
    if not icon.isNull():
        app.setWindowIcon(icon)

    win = MainWindow()
    win.show()

    # 支持「右键 PDF → 用此程序打开」或命令行传参，自动导入
    paths = [a for a in sys.argv[1:] if os.path.exists(a)]
    if paths:
        QTimer.singleShot(600, lambda: win.on_files(paths))

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
