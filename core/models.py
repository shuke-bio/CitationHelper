"""数据模型：文献记录与作者。"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any


@dataclass
class Author:
    family: str = ""          # 姓（英文为姓氏，中文为全名）
    given: str = ""           # 名（英文为名，含缩写）
    sequence: str = ""        # first / additional
    affiliation: str = ""

    @property
    def display_family(self) -> str:
        return (self.family or self.given or "").strip()

    @property
    def is_cjk(self) -> bool:
        s = f"{self.family}{self.given}"
        return any("\u4e00" <= ch <= "\u9fff" for ch in s)

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Author":
        return cls(
            family=d.get("family", ""),
            given=d.get("given", ""),
            sequence=d.get("sequence", ""),
            affiliation=d.get("affiliation", ""),
        )


@dataclass
class Reference:
    """一条文献记录。所有字段都是字符串，方便直接拼装与手工编辑。"""

    uid: str = ""
    title: str = ""
    title_en: str = ""
    authors: list[Author] = field(default_factory=list)
    journal: str = ""
    journal_abbr: str = ""
    year: str = ""
    month: str = ""
    day: str = ""
    volume: str = ""
    issue: str = ""
    page_first: str = ""
    page_last: str = ""
    e_page: str = ""            # 电子附页号（Cell：249-261.e12 中的 e12）
    article_number: str = ""
    doi: str = ""
    type: str = "J"                 # J / M / C / D / R / S / N
    language: str = "en"           # en / zh
    publisher: str = ""
    place: str = ""
    lang_note: str = ""
    source: str = ""               # crossref / pdf / ris / manual
    filename: str = ""
    confidence: str = ""          # high / medium / low
    warnings: list[str] = field(default_factory=list)
    raw: dict[str, Any] = field(default_factory=dict)

    # ---------- 派生值 ----------
    @property
    def first_author(self) -> Author | None:
        return self.authors[0] if self.authors else None

    @property
    def corr_author(self) -> Author | None:
        for a in self.authors:
            if a.sequence == "corresponding":
                return a
        return self.authors[-1] if self.authors else None

    @staticmethod
    def split_e_page(value: str) -> tuple[str, str]:
        """把 '3678.e21' 拆成 ('3678', 'e21')；无电子附页号时返回 (原值, '')。"""
        import re
        m = re.search(r"\.(e\d+[A-Za-z0-9]*)$", value or "")
        if m:
            return value[:m.start()], m.group(1)
        return value or "", ""

    @property
    def page_first_main(self) -> str:
        return self.split_e_page(self.page_first)[0]

    @property
    def page_last_main(self) -> str:
        return self.split_e_page(self.page_last)[0]

    @property
    def e_page_full(self) -> str:
        if self.e_page:
            return self.e_page
        return self.split_e_page(self.page_last)[1] or self.split_e_page(self.page_first)[1]

    @property
    def pages(self) -> str:
        first, last = self.page_first_main, self.page_last_main
        if first and last and last != first:
            return f"{first}-{last}"
        if first:
            return first
        # 电子刊常只有文章号，引用时可当作页码
        return self.article_number

    @property
    def date_full(self) -> str:
        parts = [p for p in (self.year, self.month, self.day) if p]
        return "-".join(parts)

    @property
    def is_chinese(self) -> bool:
        return self.language == "zh"

    def get(self, key: str, default: str = "") -> str:
        return getattr(self, key, default) or ""

    # ---------- 序列化 ----------
    def to_dict(self) -> dict:
        d = asdict(self)
        d["authors"] = [a.to_dict() for a in self.authors]
        return d

    @classmethod
    def from_dict(cls, d: dict) -> "Reference":
        d = dict(d or {})
        d["authors"] = [Author.from_dict(a) if isinstance(a, dict) else a for a in d.get("authors", [])]
        allowed = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        return cls(**{k: v for k, v in d.items() if k in allowed})

    def clean(self) -> "Reference":
        """清洗常见脏数据：多余空格、结尾句点、HTML 标签等。"""
        import re

        for f in ("title", "title_en", "journal", "journal_abbr", "volume",
                  "issue", "page_first", "page_last", "e_page", "article_number", "doi",
                  "publisher", "place"):
            v = getattr(self, f, "")
            if isinstance(v, str) and v:
                v = re.sub(r"<[^>]+>", "", v)
                v = re.sub(r"[\u2010\u2011\u2012\u2013\u2014]", "-", v)
                v = re.sub(r"\s+", " ", v).strip()
                setattr(self, f, v)
        if self.title:
            self.title = self.title.rstrip(" .")
        # 页码可能是 "123-130" 粘在一起的
        if not self.page_last and self.page_first and "-" in self.page_first:
            head, _, tail = self.page_first.partition("-")
            self.page_first, self.page_last = head.strip(), tail.strip()
        # 电子附页号独立成字段，便于按模板决定是否输出
        if not self.e_page:
            for attr in ("page_last", "page_first"):
                main, ep = self.split_e_page(getattr(self, attr))
                if ep:
                    self.e_page = ep
                    setattr(self, attr, main)
                    break
        return self
