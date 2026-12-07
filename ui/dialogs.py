"""辅助对话框与轻量控件。"""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QDialog, QDialogButtonBox, QFormLayout, QLineEdit,
                               QCheckBox, QVBoxLayout, QLabel, QProgressBar,
                               QHBoxLayout, QWidget, QInputDialog)

from core.tags import TAG_MAP


class QProgressBarLite(QWidget):
    """细进度条，默认隐藏。"""
    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)
        self.bar = QProgressBar()
        self.bar.setTextVisible(False)
        self.bar.setFixedHeight(6)
        self.lbl = QLabel("")
        self.lbl.setObjectName("SectionHint")
        lay.addWidget(self.bar, 1)
        lay.addWidget(self.lbl)
        self.hide()

    def start(self, total: int):
        self.bar.setRange(0, max(1, total))
        self.bar.setValue(0)
        self.lbl.setText(f"0 / {total}")
        self.show()

    def set_value(self, done: int, total: int):
        self.bar.setRange(0, max(1, total))
        self.bar.setValue(done)
        self.lbl.setText(f"{done} / {total}")
        self.show()

    def stop(self):
        self.hide()


class TagEditDialog(QDialog):
    def __init__(self, token: dict, parent=None):
        super().__init__(parent)
        self.token = dict(token)
        tag = token.get("tag", "")
        label = TAG_MAP.get(tag).label if tag in TAG_MAP else tag
        self.setWindowTitle(f"编辑标签：{label}")
        self.setMinimumWidth(420)

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 12)
        root.setSpacing(10)

        tip = QLabel("前缀/后缀紧贴字段输出（如年份的左右括号）；分隔符只在该标签前面有内容时插入。")
        tip.setObjectName("SectionHint")
        tip.setWordWrap(True)
        root.addWidget(tip)

        form = QFormLayout()
        form.setSpacing(8)
        self.f_lead = QLineEdit(token.get("lead", ""))
        self.f_lead.setPlaceholderText("如：一个空格、\", \"、\": \"")
        self.f_prefix = QLineEdit(token.get("prefix", ""))
        self.f_prefix.setPlaceholderText("如：（")
        self.f_suffix = QLineEdit(token.get("suffix", ""))
        self.f_suffix.setPlaceholderText("如：）")
        self.f_text = QLineEdit(token.get("text", ""))
        self.f_text.setPlaceholderText("固定文字，如句点、刊名缩写前的点")

        form.addRow("分隔符 lead", self.f_lead)
        form.addRow("前缀 prefix", self.f_prefix)
        form.addRow("后缀 suffix", self.f_suffix)
        if tag == "text":
            form.addRow("自定义文字", self.f_text)
        root.addLayout(form)

        row = QHBoxLayout()
        self.chk_italic = QCheckBox("斜体")
        self.chk_italic.setChecked(bool(token.get("italic")))
        self.chk_bold = QCheckBox("加粗")
        self.chk_bold.setChecked(bool(token.get("bold")))
        self.chk_strip = QCheckBox("去掉句点")
        self.chk_strip.setChecked(bool(token.get("strip_periods")))
        row.addWidget(self.chk_italic)
        row.addWidget(self.chk_bold)
        row.addWidget(self.chk_strip)
        row.addStretch(1)
        root.addLayout(row)

        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.button(QDialogButtonBox.Ok).setText("确定")
        btns.button(QDialogButtonBox.Ok).setObjectName("Primary")
        btns.button(QDialogButtonBox.Cancel).setText("取消")
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        root.addWidget(btns)

    def result_token(self) -> dict:
        t = dict(self.token)
        for key, widget in (("lead", self.f_lead), ("prefix", self.f_prefix),
                            ("suffix", self.f_suffix)):
            val = widget.text()
            if val:
                t[key] = val
            else:
                t.pop(key, None)
        if self.token.get("tag") == "text":
            t["text"] = self.f_text.text()
        for key, chk in (("italic", self.chk_italic), ("bold", self.chk_bold),
                         ("strip_periods", self.chk_strip)):
            if chk.isChecked():
                t[key] = True
            else:
                t.pop(key, None)
        return t


class SimpleInputDialog(QDialog):
    @staticmethod
    def get_text(parent, title: str, label: str, default: str = "") -> tuple[str, bool]:
        text, ok = QInputDialog.getText(parent, title, label, QLineEdit.Normal, default)
        return text, ok
