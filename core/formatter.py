"""把文献渲染成引用文本，并导出纯文本 / RTF / HTML。"""
from __future__ import annotations

import re
from dataclasses import dataclass, field, replace

from .authors import AuthorStyle
from .models import Reference
from .tags import RenderContext, render_template, split_styles, tidy


@dataclass
class OutputOptions:
    italic_journal: bool = True       # 期刊名自动斜体
    bold_volume: bool = False         # 卷号自动加粗
    blank_line_between: bool = False  # 条目间空行
    hanging: bool = False             # 是否输出悬挂缩进提示（仅界面预览用）
    date_format: str = "iso"


def _apply_auto_style(template: list[dict], opt: OutputOptions) -> list[dict]:
    out = []
    for tok in template:
        t = dict(tok)
        if t.get("tag") in ("journal", "journal_abbr"):
            # 显式覆盖模板自带的 italic，否则取消勾选后仍斜体
            t["italic"] = bool(opt.italic_journal)
        if opt.bold_volume and t.get("tag") == "volume":
            t["bold"] = True
        out.append(t)
    return out


def render_ref(ref: Reference, template: list[dict], style: AuthorStyle,
               index: int = 1, total: int = 0, opt: OutputOptions | None = None,
               authors_n: int = 3, tpl_options: dict | None = None) -> str:
    opt = opt or OutputOptions()
    if tpl_options and tpl_options.get("italic_journal") is False:
        opt = replace(opt, italic_journal=False)
    ctx = RenderContext(author_style=style, index=index, total=total,
                        authors_n=authors_n, date_format=opt.date_format)
    return render_template(_apply_auto_style(template, opt), ref, ctx)


def render_list(refs: list[Reference], template: list[dict], style: AuthorStyle,
                opt: OutputOptions | None = None, authors_n: int = 3,
                numbered: bool = False) -> list[str]:
    opt = opt or OutputOptions()
    total = len(refs)
    out = []
    for i, r in enumerate(refs, 1):
        line = render_ref(r, template, style, i, total, opt, authors_n)
        if not line:
            continue
        if numbered:
            line = f"[{i}] {line}"
        out.append(line)
    return out


def build_text(lines: list[str], opt: OutputOptions | None = None) -> str:
    opt = opt or OutputOptions()
    sep = "\n\n" if opt.blank_line_between else "\n"
    return sep.join(lines)


# ---------------- 富文本 ----------------
def to_html(lines: list[str]) -> str:
    """把带样式标记的行转成 Word 可识别的 HTML。"""
    rows = []
    for line in lines:
        seg = []
        for text, italic, bold in split_styles(line):
            esc = (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                   .replace("\n", "<br>"))
            if italic:
                esc = f"<i>{esc}</i>"
            if bold:
                esc = f"<b>{esc}</b>"
            seg.append(esc)
        rows.append('<p style="margin:0">' + "".join(seg) + "</p>")
    return ("<html><head><meta charset='utf-8'></head><body>"
            + "".join(rows) + "</body></html>")


def _rtf_escape(text: str) -> str:
    out = []
    for ch in text:
        if ch in ("\\", "{", "}"):
            out.append("\\" + ch)
        elif ch == "\n":
            out.append("\\par ")
        elif ch == "\t":
            out.append("\\tab ")
        elif ord(ch) < 128:
            out.append(ch)
        else:
            code = ord(ch)
            out.append(f"\\u{code}?")
    return "".join(out)


def to_rtf(lines: list[str], font: str = "宋体", size_halfpt: int = 24) -> str:
    body = []
    for line in lines:
        segs = []
        for text, italic, bold in split_styles(line):
            esc = _rtf_escape(text)
            if bold:
                esc = "{\\b " + esc + "}"
            if italic:
                esc = "{\\i " + esc + "}"
            segs.append(esc)
        body.append("".join(segs) + "\\par")
    head = ("{\\rtf1\\ansi\\ansicpg936\\deff0"
            "{\\fonttbl{\\f0\\fnil\\fcharset134 " + font + ";}}"
            "\\viewkind4\\uc1\\pard\\f0\\fs" + str(size_halfpt) + " ")
    return head + "\n".join(body) + "}"


def to_plain(lines: list[str]) -> str:
    out = []
    for line in lines:
        out.append("".join(t for t, _, _ in split_styles(line)))
    return "\n".join(out)


# ---------------- 排序 / 去重 ----------------
def sort_refs(refs: list[Reference], mode: str = "input") -> list[Reference]:
    if mode == "author":
        return sorted(refs, key=lambda r: ((r.first_author.family if r.first_author else "").lower(),
                                           r.year))
    if mode == "year":
        return sorted(refs, key=lambda r: (r.year or "9999", (r.first_author.family if r.first_author else "").lower()))
    if mode == "title":
        return sorted(refs, key=lambda r: (r.title or "").lower())
    return list(refs)


def dedupe(refs: list[Reference]) -> tuple[list[Reference], int]:
    seen: set[str] = set()
    out = []
    removed = 0
    for r in refs:
        key = (r.doi.lower() if r.doi else
               re.sub(r"\W+", "", (r.title or "").lower())[:60])
        if key and key in seen:
            removed += 1
            continue
        if key:
            seen.add(key)
        out.append(r)
    return out, removed
