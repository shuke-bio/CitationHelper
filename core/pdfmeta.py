"""PDF 解析：文本层、内嵌元数据、DOI 识别、离线启发式字段猜测。"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field

import pymupdf

DOI_RE = re.compile(r"10\.\d{4,9}/[^\s\"<>{}|\\^`\[\]]+", re.I)
ARXIV_RE = re.compile(r"arXiv:\s*(\d{4}\.\d{4,5})(?:v\d+)?", re.I)

STRICT_DOI = re.compile(r"^10\.\d{4,9}/[a-zA-Z0-9._;:()/<>\[\]-]+$")


@dataclass
class PdfInfo:
    path: str = ""
    filename: str = ""
    text: str = ""
    text_len: int = 0
    page_count: int = 0
    metadata: dict = field(default_factory=dict)
    doi: str = ""
    arxiv: str = ""
    has_text_layer: bool = True
    guess: dict = field(default_factory=dict)
    error: str = ""


# 学术 PDF 常把连字符/空格映射到私用区码位（Symbol 字体），先归一化
PUA_MAP = str.maketrans({"\uf02d": "-", "\uf02e": "-", "\uf020": " ",
                         "\uf0b7": "·", "\uf0d7": "×", "\uf02b": "+"})


def _clean_pua(s: str) -> str:
    return s.translate(PUA_MAP) if s else s


JUNK_TITLE_RE = re.compile(
    r"(?i)(microsoft\s*word|untitled|^document\b|\bdocx?\b|\.(docx?|pdf|ppt|indd)\s*$|"
    r"摘要|关键词|abstract|keywords|中图分类号|收稿日期|基金项目)"
)


# 中文期刊常用的中国 DOI 注册前缀（正文里被引的国际文献 DOI 不在此列）
CN_DOI_PREFIX = ("10.3724/", "10.16288/", "10.1360/", "10.11869/", "10.3969/",
                 "10.11707/", "10.13304/", "10.16420/")
CN_DOI_JOURNAL = (
    ("10.3724/sp.j.1006", ("作物学报", "Acta Agron. Sin.")),
    ("10.16288/", ("遗传", "Hereditas (Beijing)")),
    ("10.11869/", ("植物遗传资源学报", "J. Plant Genet. Resour.")),
    ("10.11707/", ("中国农业科学", "Sci. Agric. Sin.")),
)


def _title_plausible(t: str, text: str) -> bool:
    """内嵌 title 是否可信：不能是模板残留，且应在首页正文里出现。"""
    if not t or len(t) < 8 or JUNK_TITLE_RE.search(t):
        return False
    flat = re.sub(r"[\s\u3000]", "", t).lower()
    body = re.sub(r"[\s\u3000]", "", text).lower()
    return flat[:10] in body or flat[:6] in body


def _sanitize_doi(raw: str) -> str:
    s = raw.strip()
    s = re.sub(r"(?i)^\s*(?:https?://(?:dx\.)?doi\.org/|doi[:\s]\s*)", "", s)
    s = s.split(" doi:")[0].split(" DOI:")[0]
    s = s.rstrip(".,;:)]}>\u2019\u201d'")
    # 去掉粘连的中文/括号尾巴
    s = re.split(r"[\u4e00-\u9fff]", s)[0]
    s = s.rstrip(".,;:)]}>")
    return s.strip()


def _valid_doi(s: str) -> bool:
    if not STRICT_DOI.match(s or ""):
        return False
    if len(s) < 7 or len(s) > 120:
        return False
    return True


def find_dois(text: str) -> list[str]:
    """从文本中找 DOI，返回按可信度排序的候选。"""
    cands: list[tuple[int, str]] = []
    lines = text.splitlines()

    # 1) DOI 声明行
    for i, line in enumerate(lines):
        if re.search(r"(?i)\bdoi\b|\bhttps?://(dx\.)?doi\.org", line):
            for m in DOI_RE.finditer(line):
                cands.append((0, _sanitize_doi(m.group(0))))
            # 声明行尾部断裂时拼接下一行
            if i + 1 < len(lines) and line.rstrip().endswith(("/", "-", ".")):
                joined = line.rstrip() + lines[i + 1].strip()
                for m in DOI_RE.finditer(joined):
                    cands.append((1, _sanitize_doi(m.group(0))))

    # 2) 全文匹配
    for m in DOI_RE.finditer(text):
        cands.append((2, _sanitize_doi(m.group(0))))

    # 3) 跨行断裂修复
    squashed = re.sub(r"\s*\n\s*", "", text)
    for m in DOI_RE.finditer(squashed):
        cands.append((3, _sanitize_doi(m.group(0))))

    out: list[str] = []
    seen: set[str] = set()
    for pri, d in sorted(cands, key=lambda x: x[0]):
        low = d.lower()
        if low in seen or not _valid_doi(d):
            continue
        # 排除参考文献里常见的非本文 DOI：取首个高可信候选即可
        seen.add(low)
        out.append(d)
        if len(out) >= 6:
            break
    return out


def _guess_title(page) -> str:
    """按字号最大的文本块猜标题；同一块内的多行合并，兼容中文标题折行。"""
    try:
        blocks = page.get_text("dict").get("blocks", [])
    except Exception:
        return ""
    rows: list[tuple[float, float, list[str]]] = []
    for b in blocks:
        if b.get("type") != 0:
            continue
        lines: list[str] = []
        size = 0.0
        for line in b.get("lines", []):
            txt = "".join(s.get("text", "") for s in line.get("spans", []))
            if txt.strip():
                lines.append(txt.strip())
                size = max(size, max((s.get("size", 0) for s in line.get("spans", [])),
                                     default=0))
        if not lines:
            continue
        y = b.get("bbox", [0, 0, 0, 0])[1]
        rows.append((size, y, lines))
    if not rows:
        return ""

    rows.sort(key=lambda t: -t[0])
    top_size = rows[0][0]
    cands = [r for r in rows if r[0] >= top_size * 0.92
             and r[1] < page.rect.height * 0.45]
    if not cands:
        cands = [r for r in rows if r[0] >= top_size * 0.92]
    if not cands:
        return ""

    def _join(lines: list[str]) -> str:
        raw = "".join(lines) if re.search(r"[\u4e00-\u9fff]", "".join(lines)) \
            else " ".join(lines)
        return re.sub(r"\s+", " ", raw).strip()

    best = ""
    for _, _, lines in cands:
        t = _join(lines)
        if JUNK_TITLE_RE.search(t):
            continue
        if len(t) > len(best):
            best = t
    if len(best) < 8:
        return ""
    return best


def _guess_authors(page, title: str) -> str:
    if not title:
        return ""
    try:
        text = page.get_text("text")
    except Exception:
        return ""
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    flat_title = re.sub(r"\s", "", title)
    for i, line in enumerate(lines):
        flat = re.sub(r"\s", "", line)
        if not flat:
            continue
        hit = flat_title[:12] == flat[:12] or (len(flat) >= 10 and flat in flat_title)
        if hit:
            for j in range(i + 1, min(i + 4, len(lines))):
                cand = lines[j]
                flat_c = re.sub(r"\s", "", cand)
                if flat_c and flat_c in flat_title:
                    continue
                if re.search(r"[\u4e00-\u9fff]", cand) and len(cand) < 60:
                    return cand
                if (cand.count(",") >= 1 or " and " in cand) and len(cand) < 200 \
                        and not re.search(r"(?i)abstract|keywords|doi|received", cand):
                    return cand
    return ""


CN_JOURNAL_HEAD = re.compile(
    r"(?P<journal>[\u4e00-\u9fff]{2,12}学报|[\u4e00-\u9fff]{2,10}通报|"
    r"遗传|中国农业科学|生物工程学报|作物杂志|植物生理学报|园艺学报|分子植物育种)"
)
CN_VOL_ISSUE = re.compile(r"第\s*(\d+)\s*卷\s*第\s*(\d+)\s*期|Vol\.?\s*(\d+)\s*No\.?\s*(\d+)", re.I)
CN_YEAR_PAGES = re.compile(
    r"(20\d{2}|19\d{2})\s*(?:年)?\s*(?:\d{1,2}\s*月)?\s*[,，]?\s*"
    r"(\d{1,3})\s*(?:\(\s*(\d{1,2})\s*\)|（\s*(\d{1,2})\s*）)\s*[:：]\s*"
    r"(\d{1,5})\s*(?:[-–—―‐~～]|\s)\s*(\d{1,5})"
)


def parse_chinese_header(text: str) -> dict:
    """从中文期刊首页文本里尽力提取年卷期页与刊名。"""
    out: dict[str, str] = {}
    m = CN_YEAR_PAGES.search(text)
    if m:
        out["year"] = m.group(1)
        out["volume"] = m.group(2)
        out["issue"] = m.group(3) or m.group(4) or ""
        pf, pl = m.group(5), m.group(6)
        out["page_first"] = pf
        try:
            # 空格分隔时易误吞下一行数字，末页必须大于首页
            out["page_last"] = pl if int(pl) > int(pf) else ""
        except ValueError:
            out["page_last"] = ""
    m2 = CN_VOL_ISSUE.search(text)
    if m2:
        out.setdefault("volume", m2.group(1) or m2.group(3) or "")
        out.setdefault("issue", m2.group(2) or m2.group(4) or "")
    # 刊名只在页眉区（前 400 字）内匹配，避免正文参考文献误命中
    head = re.sub(r"\s+", " ", text[:400])
    for cn, meta in _cn_names().items():
        if cn in head:
            out.setdefault("journal", cn)
            out.setdefault("journal_abbr", meta.get("abbr", ""))
            out.setdefault("language", "zh")
            break
    return {k: v for k, v in out.items() if v}


def _extend_cn_title(title: str, text: str) -> str:
    """中文标题常折成 2–3 行：若下一行不含人名分隔符，则接续。"""
    if not title or not re.search(r"[\u4e00-\u9fff]", title):
        return title
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    flat = re.sub(r"\s", "", title)
    for i, line in enumerate(lines):
        if re.sub(r"\s", "", line) != flat:
            continue
        out = title
        for j in range(i + 1, min(i + 3, len(lines))):
            nxt = lines[j]
            if not re.search(r"[\u4e00-\u9fff]", nxt):
                break
            if re.search(r"[，,、]", nxt) or re.search(r"(?i)摘要|关键词|abstract", nxt):
                break
            if len(nxt) > len(title) + 6:
                break
            out += nxt
        return out
    return title


def _cn_names() -> dict:
    from .journaldb import CN_JOURNALS
    return CN_JOURNALS


def read_pdf(path: str, max_pages: int = 2) -> PdfInfo:
    info = PdfInfo(path=path, filename=os.path.basename(path))
    try:
        doc = pymupdf.open(path)
    except Exception as e:
        info.error = f"无法打开 PDF：{e}"
        return info
    try:
        info.page_count = doc.page_count
        info.metadata = {k: v for k, v in (doc.metadata or {}).items() if v}
        n = min(max_pages, doc.page_count)
        parts = []
        for i in range(n):
            try:
                parts.append(doc[i].get_text("text"))
            except Exception:
                continue
        # 若首页几乎没字（扫描件），再试一次 OCR 层判断
        info.text = _clean_pua("\n".join(parts))
        info.text_len = len(info.text.strip())
        info.has_text_layer = info.text_len > 120

        if info.page_count > 0:
            page = doc[0]
            is_cn = bool(re.search(r"[\u4e00-\u9fff]", info.text[:500]))
            meta_blob = " ".join(str(v) for v in info.metadata.values())
            # 中文刊正文里常引用国际文献的 DOI，中国注册前缀优先
            cand = (find_dois(info.text) + find_dois(meta_blob)) if is_cn \
                else (find_dois(meta_blob) + find_dois(info.text))
            if is_cn:
                cand.sort(key=lambda d: 0 if any(d.lower().startswith(p) for p in CN_DOI_PREFIX) else 1)
            if cand:
                info.doi = cand[0]
            ax = ARXIV_RE.search(info.text)
            if ax:
                info.arxiv = ax.group(1)

            title = (info.metadata.get("title") or "").strip()
            if not _title_plausible(title, info.text):
                title = ""
            if not title:
                title = _guess_title(page)
            title = _extend_cn_title(title, info.text)
            info.guess["title"] = re.sub(r"\s+", " ", title).strip()
            info.guess["authors_raw"] = _guess_authors(page, info.guess["title"])

            # 中文期刊特征
            if is_cn:
                info.guess.update(parse_chinese_header(info.text))
                info.guess.setdefault("language", "zh")
                if not info.guess.get("journal") and info.doi:
                    for pfx, (cn, ab) in CN_DOI_JOURNAL:
                        if info.doi.lower().startswith(pfx):
                            info.guess["journal"] = cn
                            info.guess["journal_abbr"] = ab
                            break
    finally:
        doc.close()
    return info
