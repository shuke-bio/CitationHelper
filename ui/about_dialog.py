"""关于窗口：版本、隐私、开发者、许可、第三方组件、检查更新。"""
from __future__ import annotations

import json
import os

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkReply, QNetworkRequest
from PySide6.QtWidgets import (QDialog, QHBoxLayout, QLabel, QPushButton,
                               QTextBrowser, QVBoxLayout)

from core.paths import resource_path

from .theme import PALETTES

DEVELOPER = "舒克"
EMAIL = "shuke4358@gmail.com"
GITHUB = "https://github.com/shuke-bio/Rice-skills"


def _vt(s: str) -> tuple[int, ...]:
    try:
        return tuple(int(x) for x in s.strip().lstrip("vV").split("."))
    except Exception:
        return (0,)


class AboutDialog(QDialog):
    def __init__(self, parent=None, version: str = "1.4", theme_mode: str = "light"):
        super().__init__(parent)
        self.version = version
        self.theme_mode = theme_mode
        self.setWindowTitle("关于 文献引用助手")
        self.setMinimumWidth(560)
        self.setMaximumWidth(720)
        self.resize(620, 820)

        c = PALETTES.get(theme_mode, PALETTES["light"])
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 14)
        root.setSpacing(8)

        head = QHBoxLayout()
        head.setSpacing(10)
        head.addStretch(1)
        self.lbl_status = QLabel("")
        self.lbl_status.setObjectName("SectionHint")
        head.addWidget(self.lbl_status)
        self.btn_check = QPushButton("检查更新")
        self.btn_check.clicked.connect(self._check_update)
        head.addWidget(self.btn_check)
        root.addLayout(head)

        self.browser = QTextBrowser()
        self.browser.setOpenExternalLinks(True)
        self.browser.setHtml(self._html(c))
        root.addWidget(self.browser, 1)

        bottom = QHBoxLayout()
        self.btn_open = QPushButton("打开发布页")
        self.btn_open.setVisible(False)
        self.btn_open.clicked.connect(self._open_release)
        bottom.addWidget(self.btn_open)
        bottom.addStretch(1)
        self.btn_third = QPushButton("第三方声明")
        self.btn_third.clicked.connect(self._show_third_party)
        bottom.addWidget(self.btn_third)
        self.btn_close = QPushButton("关闭")
        self.btn_close.setObjectName("Primary")
        self.btn_close.clicked.connect(self.accept)
        bottom.addWidget(self.btn_close)
        root.addLayout(bottom)

        self._nam = QNetworkAccessManager(self)
        self._reply = None
        self._release_url = ""

        # 让「检查更新」的按钮颜色跟随主题
        self.setStyleSheet(f"QDialog {{ background: {c['panel']}; }}")

    # ---------------------------------------------------------------- 内容
    def _html(self, c: dict) -> str:
        link = c["primary"]
        muted = c["text_muted"]
        text = c["text"]
        return f"""
<div style="color:{text}; font-size:13px; line-height:165%;">
  <div style="font-size:22px; font-weight:700; margin-top:4px;">文献引用助手</div>
  <div style="color:{muted};">
    版本 v{self.version}　·　Windows 桌面版
  </div>

  <h3 style="margin:14px 0 4px 0;">隐私</h3>
  全部解析在本机完成，PDF 内容不会上传，也不收集任何使用数据。<br>
  唯一的联网动作：导入时向 Crossref 查询 DOI 元数据；点「检查更新」时访问你配置的更新地址。
  两者都不发送文件内容，只发送 DOI 或版本号。

  <h3 style="margin:14px 0 4px 0;">开发者</h3>
  {DEVELOPER}<br>
  <span style="color:{muted};">© 2026　保留署名权</span><br>
  问题反馈：<a href="mailto:{EMAIL}" style="color:{link};">{EMAIL}</a>

  <h3 style="margin:14px 0 4px 0;">许可</h3>
  本程序为个人学术工具，按「现状」提供，可自由使用、修改、再分发；
  再分发时请保留本说明中的署名与第三方许可声明。

  <h3 style="margin:14px 0 4px 0;">第三方组件</h3>
  <table cellspacing="0" cellpadding="2" style="color:{text};">
    <tr><td>PySide6 / Qt 6</td><td style="padding-left:12px; color:{muted};">LGPLv3</td></tr>
    <tr><td>PyMuPDF（PDF 解析）</td><td style="padding-left:12px; color:{muted};">AGPL-3.0</td></tr>
    <tr><td>python-docx（Word 导出）</td><td style="padding-left:12px; color:{muted};">MIT</td></tr>
    <tr><td>lxml</td><td style="padding-left:12px; color:{muted};">BSD-3-Clause</td></tr>
    <tr><td>PyInstaller（打包）</td><td style="padding-left:12px; color:{muted};">GPLv2 + 例外条款</td></tr>
  </table>
  <div style="color:{muted}; margin-top:4px;">
    注意：PyMuPDF 采用 AGPL-3.0，若要闭源分发本程序需另行取得 Artifex 商业授权。
  </div>

  <h3 style="margin:14px 0 4px 0;">免责声明</h3>
  <span style="color:#C42B2B;">引用格式按各刊公开的 CSL 样式或作者指南实现，仍可能与最新要求有出入，
  投稿前请按目标期刊模板复核一遍。</span><br>
  程序不对因格式差异导致的退稿、返修承担责任。中文刊个别文章首页不印年卷期页，需手动补一次。
</div>
"""

    # ---------------------------------------------------------------- 更新
    def _update_url(self) -> str:
        try:
            with open(resource_path(os.path.join("data", "update.json")),
                      encoding="utf-8") as f:
                return (json.load(f) or {}).get("update_url", "").strip()
        except Exception:
            return ""

    def _check_update(self):
        url = self._update_url()
        if not url:
            self.lbl_status.setText("未配置更新源（data/update.json）")
            return
        self.lbl_status.setText("正在检查…")
        self.btn_check.setEnabled(False)
        req = QNetworkRequest(QUrl(url))
        req.setTransferTimeout(8000)
        req.setHeader(QNetworkRequest.UserAgentHeader, f"RefAssist/{self.version}")
        self._reply = self._nam.get(req)
        self._reply.finished.connect(self._on_update)

    def _on_update(self):
        self.btn_check.setEnabled(True)
        r = self._reply
        if r is None:
            return
        if r.error() != QNetworkReply.NetworkError.NoError:
            self.lbl_status.setText("检查失败：网络不可用")
            return
        try:
            data = json.loads(bytes(r.readAll()).decode("utf-8"))
        except Exception:
            self.lbl_status.setText("检查失败：更新信息格式不对")
            return
        latest = str(data.get("version", "")).strip()
        url = str(data.get("url", "")).strip()
        if latest and _vt(latest) > _vt(self.version):
            self.lbl_status.setText(f"发现新版本 v{latest}")
            self._release_url = url
            self.btn_open.setVisible(bool(url))
            notes = str(data.get("notes", "")).strip()
            if notes:
                self.lbl_status.setToolTip(notes)
        else:
            self.lbl_status.setText(f"已是最新版本 v{self.version}")

    def _open_release(self):
        if self._release_url:
            QDesktopServices.openUrl(QUrl(self._release_url))

    def _show_third_party(self):
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.information(
            self, "第三方声明",
            "PySide6 / Qt 6 —— LGPLv3\n"
            "PyMuPDF —— AGPL-3.0（闭源分发需 Artifex 商业授权）\n"
            "python-docx —— MIT\n"
            "lxml —— BSD-3-Clause\n"
            "PyInstaller —— GPLv2 + 例外条款\n\n"
            "完整许可文本见各项目官方仓库。")
