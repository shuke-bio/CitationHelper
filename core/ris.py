"""RIS / 知网 NoteExpress 导入。"""
from __future__ import annotations

import re

from .models import Author, Reference


def _is_single_name(n: str) -> bool:
    """判断 "Smith, John A." 这种是单个作者，而不是两个作者。"""
    parts = [p.strip() for p in n.split(",")]
    if len(parts) != 2:
        return False
    fam, giv = parts
    if not fam or not giv:
        return False
    if re.search(r"[\u4e00-\u9fff]", fam):
        return False          # 中文姓名一般不带逗号，出现即视为分隔
    return bool(re.fullmatch(r"[A-Za-z][A-Za-z\-. ']*", giv))


def _split_authors(s: str) -> list[Author]:
    s = s.replace("；", ";").replace("，", ";").strip()
    if not s:
        return []
    names = [x.strip() for x in s.split(";") if x.strip()]
    # 只有整串没有分号、且看起来是多人并列时才按逗号再拆
    if len(names) == 1 and names[0].count(",") >= 1 and not _is_single_name(names[0]):
        names = [p.strip() for p in names[0].split(",") if p.strip()]
    out = []
    for i, n in enumerate(names):
        n = re.sub(r"\s+", " ", n).strip()
        seq = "first" if i == 0 else "additional"
        if re.search(r"[\u4e00-\u9fff]", n):
            out.append(Author(family=re.sub(r"\s+", "", n), given="", sequence=seq))
        elif "," in n and _is_single_name(n):
            fam, _, giv = n.partition(",")
            out.append(Author(family=fam.strip(), given=giv.strip(), sequence=seq))
        elif " " in n and not re.search(r"[\u4e00-\u9fff]", n):
            fam, _, giv = n.partition(" ")
            out.append(Author(family=fam, given=giv, sequence=seq))
        else:
            out.append(Author(family=n, given="", sequence=seq))
    return out


RIS_MAP = {
    "TY": "type", "TI": "title", "T1": "title", "AU": "author", "A1": "author",
    "JO": "journal", "JF": "journal", "T2": "journal", "JA": "journal_abbr",
    "PY": "year", "Y1": "year", "DA": "date", "VL": "volume", "IS": "issue",
    "SP": "page_first", "EP": "page_last", "DO": "doi", "PB": "publisher",
    "CY": "place", "LA": "language", "AB": "abstract", "KW": "keyword",
}

RIS_TYPE = {"JOUR": "J", "BOOK": "M", "CHAP": "C", "CONF": "C", "THES": "D",
            "RPRT": "R", "GEN": "J", "ELEC": "J"}


def parse_ris(text: str) -> list[Reference]:
    records: list[dict] = []
    cur: dict | None = None
    last_tag = ""
    for raw in text.splitlines():
        line = raw.rstrip()
        m = re.match(r"^([A-Z][A-Z0-9])\s{1,2}-\s?(.*)$", line)
        if m:
            tag, val = m.group(1), m.group(2).strip()
            if tag == "TY":
                cur = {"TY": [val]}
                records.append(cur)
                last_tag = tag
                continue
            if cur is None:
                continue
            cur.setdefault(tag, []).append(val)
            last_tag = tag
        elif cur is not None and last_tag and line.strip():
            # 续行
            if cur.get(last_tag):
                cur[last_tag][-1] += " " + line.strip()
    out: list[Reference] = []
    for r in records:
        ref = _ris_to_ref(r)
        if ref:
            out.append(ref)
    return out


def _ris_to_ref(r: dict) -> Reference | None:
    authors: list[Author] = []
    for a in r.get("AU", []) + r.get("A1", []):
        authors.extend(_split_authors(a))
    title = " ".join(r.get("TI", []) + r.get("T1", [])).strip()
    if not title:
        return None
    journal = " ".join(r.get("JO", []) + r.get("JF", []) + r.get("T2", [])).strip()
    year = ""
    for key in ("PY", "Y1"):
        if r.get(key):
            year = re.sub(r"\D", "", r[key][0])[:4]
            break
    page = " ".join(r.get("SP", [])).strip()
    tail = " ".join(r.get("EP", [])).strip()
    pfirst, plast = page, tail
    if "-" in page and not tail:
        pfirst, _, plast = page.partition("-")
    ref = Reference(
        title=re.sub(r"<[^>]+>", "", title),
        authors=authors,
        journal=journal,
        journal_abbr=" ".join(r.get("JA", [])).strip(),
        year=year,
        volume=" ".join(r.get("VL", [])).strip(),
        issue=" ".join(r.get("IS", [])).strip(),
        page_first=pfirst.strip(), page_last=plast.strip(),
        doi=" ".join(r.get("DO", [])).strip(),
        publisher=" ".join(r.get("PB", [])).strip(),
        place=" ".join(r.get("CY", [])).strip(),
        type=RIS_TYPE.get((r.get("TY") or ["JOUR"])[0].upper(), "J"),
        language="zh" if re.search(r"[\u4e00-\u9fff]", title) else "en",
        source="ris",
        confidence="high",
    )
    return ref.clean()


# ---------------- 知网 NoteExpress / 参考文献导出 ----------------
NE_KEYS = {
    "题名": "title", "标题": "title", "作者": "authors", "来源": "journal",
    "刊名": "journal", "年": "year", "年份": "year", "卷": "volume",
    "期": "issue", "页码": "pages", "页数": "pages", "DOI": "doi",
    "出版单位": "publisher", "关键词": "keywords", "摘要": "abstract",
    "日期": "date", "文献类型": "type", "语言": "language",
}


def parse_noteexpress(text: str) -> list[Reference]:
    """解析知网「NoteExpress」或「自定义」导出文本。"""
    blocks = re.split(r"\n\s*\n", text.strip())
    out: list[Reference] = []
    for block in blocks:
        fields: dict[str, str] = {}
        for line in block.splitlines():
            line = line.strip()
            if not line:
                continue
            m = re.match(r"^([^:：]{1,8})[:：]\s*(.*)$", line)
            if not m:
                continue
            key, val = m.group(1).strip(), m.group(2).strip()
            if key in NE_KEYS:
                fields[NE_KEYS[key]] = val
        if not fields.get("title"):
            continue
        pages = fields.get("pages", "")
        pfirst = plast = ""
        if pages:
            pages = pages.replace("–", "-")
            if "-" in pages:
                pfirst, _, plast = pages.partition("-")
            else:
                pfirst = pages
        ref = Reference(
            title=fields.get("title", ""),
            authors=_split_authors(fields.get("authors", "")),
            journal=fields.get("journal", ""),
            year=re.sub(r"\D", "", fields.get("year", ""))[:4],
            volume=fields.get("volume", ""),
            issue=fields.get("issue", ""),
            page_first=pfirst.strip(), page_last=plast.strip(),
            doi=fields.get("doi", ""),
            publisher=fields.get("publisher", ""),
            type="J",
            language="zh" if re.search(r"[\u4e00-\u9fff]", fields.get("title", "")) else "en",
            source="noteexpress",
            confidence="high",
        )
        out.append(ref.clean())
    return out


def load_reference_file(path: str) -> list[Reference]:
    ext = path.lower().rsplit(".", 1)[-1] if "." in path else ""
    with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
        text = f.read()
    if ext in ("ris", "txt") and re.search(r"(?m)^TY\s{1,2}-", text):
        return parse_ris(text)
    if ext in ("nbib", "enw"):
        return parse_ris(text)
    if re.search(r"(?m)^题名[:：]|^标题[:：]", text):
        return parse_noteexpress(text)
    if re.search(r"(?m)^TY\s{1,2}-", text):
        return parse_ris(text)
    # PubMed NLM 引文（网站 Cite 弹窗复制 / 存成 .txt）
    from .nlm import looks_like_nlm, parse_nlm
    if looks_like_nlm(text):
        return parse_nlm(text)
    return []
