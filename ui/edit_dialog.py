"""单条文献的字段编辑对话框。"""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QDialog, QDialogButtonBox, QFormLayout, QLineEdit,
                               QComboBox, QPlainTextEdit, QVBoxLayout, QHBoxLayout,
                               QLabel, QWidget, QScrollArea, QFrame, QPushButton,
                               QMessageBox, QApplication)

from core.authors import AuthorStyle
from core.crossref import lookup_doi
from core.models import Author, Reference
from core.pipeline import parse_author_string


def _section(text: str) -> QLabel:
    lbl = QLabel(text)
    lbl.setObjectName("SectionTitle")
    lbl.setContentsMargins(0, 6, 0, 0)
    return lbl


def _row(*widgets, stretch=None) -> QWidget:
    w = QWidget()
    h = QHBoxLayout(w)
    h.setContentsMargins(0, 0, 0, 0)
    h.setSpacing(8)
    st = stretch or [1] * len(widgets)
    for x, s in zip(widgets, st):
        h.addWidget(x, s)
    return w


class EditDialog(QDialog):
    def __init__(self, ref: Reference, parent=None):
        super().__init__(parent)
        self.ref = ref
        self.setWindowTitle("校对文献信息")
        self.setMinimumWidth(720)
        self.setMinimumHeight(640)

        root = QVBoxLayout(self)
        root.setContentsMargins(18, 16, 18, 14)
        root.setSpacing(10)

        tip = QLabel("字段可以直接改。中文期刊常需要补卷期页，英文文献一般已自动填全。")
        tip.setObjectName("SectionHint")
        tip.setWordWrap(True)
        root.addWidget(tip)

        area = QScrollArea()
        area.setWidgetResizable(True)
        area.setFrameShape(QFrame.NoFrame)
        inner = QWidget()
        form = QFormLayout(inner)
        form.setContentsMargins(2, 2, 8, 2)
        form.setSpacing(8)
        form.setLabelAlignment(Qt.AlignRight | Qt.AlignVCenter)

        self.f_title = QLineEdit(ref.title)
        self.f_title_en = QLineEdit(ref.title_en)
        self.f_journal = QLineEdit(ref.journal)
        self.f_abbr = QLineEdit(ref.journal_abbr)
        self.f_year = QLineEdit(ref.year)
        self.f_month = QLineEdit(ref.month)
        self.f_day = QLineEdit(ref.day)
        self.f_volume = QLineEdit(ref.volume)
        self.f_issue = QLineEdit(ref.issue)
        self.f_page1 = QLineEdit(ref.page_first)
        self.f_page2 = QLineEdit(ref.page_last)
        self.f_epage = QLineEdit(ref.e_page_full)
        self.f_artno = QLineEdit(ref.article_number)
        self.f_doi = QLineEdit(ref.doi)
        self.f_publisher = QLineEdit(ref.publisher)
        self.f_place = QLineEdit(ref.place)

        self.f_type = QComboBox()
        for k, v in (("J", "期刊论文 J"), ("M", "专著 M"), ("C", "会议/论文集 C"),
                     ("D", "学位论文 D"), ("R", "报告 R"), ("S", "标准 S"), ("N", "报纸 N")):
            self.f_type.addItem(v, k)
        idx = max(0, self.f_type.findData(ref.type))
        self.f_type.setCurrentIndex(idx)

        self.f_lang = QComboBox()
        self.f_lang.addItem("英文", "en")
        self.f_lang.addItem("中文", "zh")
        self.f_lang.setCurrentIndex(max(0, self.f_lang.findData(ref.language)))

        self.f_authors = QPlainTextEdit()
        self.f_authors.setPlaceholderText("每行一位作者：Smith, J. A.  或  张三")
        self.f_authors.setPlainText("\n".join(
            self._author_line(a) for a in ref.authors))
        self.f_authors.setMinimumHeight(96)

        form.addRow(_section("题录"))
        form.addRow("题目", self.f_title)
        form.addRow("英文题目", self.f_title_en)
        form.addRow("作者", self.f_authors)

        form.addRow(_section("出处"))
        form.addRow("期刊全称", self.f_journal)
        form.addRow("期刊缩写", self.f_abbr)
        self.f_year.setPlaceholderText("年")
        self.f_month.setPlaceholderText("月")
        self.f_day.setPlaceholderText("日")
        form.addRow("出版时间", _row(self.f_year, self.f_month, self.f_day))
        self.f_volume.setPlaceholderText("卷")
        self.f_issue.setPlaceholderText("期")
        form.addRow("卷 / 期", _row(self.f_volume, self.f_issue))
        self.f_page1.setPlaceholderText("起始页")
        self.f_page2.setPlaceholderText("终止页")
        self.f_artno.setPlaceholderText("电子刊文章号")
        form.addRow("页码", _row(self.f_page1, self.f_page2, self.f_artno))
        self.f_epage.setPlaceholderText("如 e12，可留空")
        form.addRow("电子附页号", self.f_epage)

        form.addRow(_section("标识"))
        self.btn_refetch = QPushButton("按 DOI 重新抓取")
        self.btn_refetch.setObjectName("Ghost")
        self.btn_refetch.setToolTip("先填好 DOI，点这里从 Crossref 拉取权威字段")
        self.btn_refetch.clicked.connect(self._refetch)
        self.f_doi.setPlaceholderText("10.xxxx/xxxxx")
        form.addRow("DOI", _row(self.f_doi, self.btn_refetch, stretch=[1, 0]))
        form.addRow("出版者", self.f_publisher)
        form.addRow("出版地", self.f_place)
        form.addRow("文献类型", self.f_type)
        form.addRow("语种", self.f_lang)

        area.setWidget(inner)
        root.addWidget(area, 1)

        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.button(QDialogButtonBox.Ok).setText("保存")
        btns.button(QDialogButtonBox.Ok).setObjectName("Primary")
        btns.button(QDialogButtonBox.Cancel).setText("取消")
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        root.addWidget(btns)

    @staticmethod
    def _author_line(a: Author) -> str:
        if a.is_cjk or not a.given:
            return a.family
        return f"{a.family}, {a.given}"

    def _refetch(self):
        doi = self.f_doi.text().strip()
        if not doi:
            QMessageBox.information(self, "提示", "请先填入 DOI，例如 10.1104/pp.22.01234")
            return
        self.btn_refetch.setEnabled(False)
        self.btn_refetch.setText("查询中…")
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            got = lookup_doi(doi)
        finally:
            QApplication.restoreOverrideCursor()
            self.btn_refetch.setEnabled(True)
            self.btn_refetch.setText("按 DOI 重新抓取")
        if not got:
            QMessageBox.warning(self, "未找到",
                                "Crossref 没有返回这条 DOI 的记录。\n"
                                "可能是 DOI 有误，或该文献未注册 DOI（中文期刊常见）。")
            return

        def fill(line_edit, value):
            if value:
                line_edit.setText(str(value))

        fill(self.f_title, got.title)
        fill(self.f_journal, got.journal)
        fill(self.f_abbr, got.journal_abbr)
        fill(self.f_year, got.year)
        fill(self.f_month, got.month)
        fill(self.f_day, got.day)
        fill(self.f_volume, got.volume)
        fill(self.f_issue, got.issue)
        fill(self.f_page1, got.page_first)
        fill(self.f_page2, got.page_last)
        fill(self.f_artno, got.article_number)
        fill(self.f_publisher, got.publisher)
        fill(self.f_doi, got.doi)
        if got.authors:
            self.f_authors.setPlainText("\n".join(self._author_line(a) for a in got.authors))
        QMessageBox.information(self, "完成", "已按 Crossref 记录更新字段，保存后生效。")

    def apply(self) -> Reference:
        r = self.ref
        r.title = self.f_title.text().strip()
        r.title_en = self.f_title_en.text().strip()
        r.journal = self.f_journal.text().strip()
        r.journal_abbr = self.f_abbr.text().strip()
        r.year = self.f_year.text().strip()
        r.month = self.f_month.text().strip()
        r.day = self.f_day.text().strip()
        r.volume = self.f_volume.text().strip()
        r.issue = self.f_issue.text().strip()
        r.page_first = self.f_page1.text().strip()
        r.page_last = self.f_page2.text().strip()
        r.e_page = self.f_epage.text().strip().lstrip(".")
        r.article_number = self.f_artno.text().strip()
        r.doi = self.f_doi.text().strip()
        r.publisher = self.f_publisher.text().strip()
        r.place = self.f_place.text().strip()
        r.type = self.f_type.currentData()
        r.language = self.f_lang.currentData()

        lines = [l.strip() for l in self.f_authors.toPlainText().splitlines() if l.strip()]
        authors: list[Author] = []
        for i, line in enumerate(lines):
            parsed = parse_author_string(line, r.language)
            if not parsed:
                continue
            a = parsed[0]
            a.sequence = "first" if i == 0 else "additional"
            authors.append(a)
        r.authors = authors
        return r.clean()
