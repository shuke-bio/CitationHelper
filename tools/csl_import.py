"""把 CSL 期刊样式转换成可拖拽的标签模板。

思路：只针对期刊论文（article-journal）这一条路径展开 bibliography layout，
把 group 的 delimiter、text 的 prefix/suffix、names 的姓名规则翻译成模板 token。
"""
from __future__ import annotations

import re
import xml.etree.ElementTree as ET

NS = {"csl": "http://purl.org/net/xbiblio/csl"}

VAR_MAP = {
    "title": "title",
    "container-title": "journal",
    "volume": "volume",
    "issue": "issue",
    "page": "pages",
    "DOI": "doi",
    "publisher": "publisher",
    "publisher-place": "place",
    "number": "issue",
    "URL": "doi_url",
    "event-place": "place",
}

TYPE_MAP = {"article-journal": "J", "book": "M", "chapter": "C",
            "paper-conference": "C", "thesis": "D", "report": "R"}


def _attr(e, k, default=""):
    return e.get(k, default)


def _style(e) -> dict:
    d = {}
    if _attr(e, "font-style") == "italic":
        d["italic"] = True
    if _attr(e, "font-weight") in ("bold", "700", "900"):
        d["bold"] = True
    return d


def _tok(tag: str, lead: str = "", prefix: str = "", suffix: str = "",
         strip: bool = False, **style) -> dict:
    t = {"tag": tag}
    if lead:
        t["lead"] = lead
    if prefix:
        t["prefix"] = prefix
    if suffix:
        t["suffix"] = suffix
    if strip:
        t["strip_periods"] = True
    t.update(style)
    return t


class CslParser:
    def __init__(self, xml_text: str):
        self.root = ET.fromstring(xml_text)
        self.macros = {m.get("name"): m for m in self.root.findall(".//csl:macro", NS)}
        self.et_al = "et al"
        for term in self.root.findall(".//csl:term[@name='and others']", NS):
            if term.text:
                self.et_al = term.text.strip()
        self.style = self._author_style()

    # ---------- 作者规则 ----------
    def _find_name_elem(self) -> ET.Element | None:
        for m in self.macros.values():
            n = m.find(".//csl:names[@variable='author']/csl:name", NS)
            if n is not None:
                return n
        bib = self.root.find(".//csl:bibliography", NS)
        if bib is not None:
            return bib.find(".//csl:names[@variable='author']/csl:name", NS)
        return None

    def _author_style(self) -> dict:
        st = {
            "name_order": "family_first",
            "initial_dot": "none",
            "family_upper": False,
            "sep": ", ",
            "last_sep": "",
            "oxford_comma": False,
            "max_count": 0,
            "et_al": "",
            "cjk_sep": ", ",
            "cjk_last_sep": "",
        }
        n = self._find_name_elem()
        if n is not None:
            if _attr(n, "name-as-sort-order") in ("all", "first"):
                st["name_order"] = "family_first"
            else:
                st["name_order"] = "given_first"
            init = _attr(n, "initialize-with", "")
            if init == "":
                st["initial_dot"] = "none"
            elif init.strip() == ".":
                st["initial_dot"] = "dot"
            else:
                st["initial_dot"] = "dot_space"
            delim = _attr(n, "delimiter", ", ")
            st["sep"] = delim
            and_ = _attr(n, "and", "")
            if and_ == "text":
                st["last_sep"] = " and "
            elif and_ == "symbol":
                st["last_sep"] = " & "
            st["oxford_comma"] = _attr(n, "delimiter-precedes-last") == "always" and bool(st["last_sep"])
            if _attr(n, "text-case") == "uppercase":
                st["family_upper"] = True
            if _attr(n, "sort-separator") == " " and st["initial_dot"] == "none":
                pass

        bib = self.root.find(".//csl:bibliography", NS)
        if bib is not None:
            try:
                etal_min = int(_attr(bib, "et-al-min", "0") or 0)
                use_first = int(_attr(bib, "et-al-use-first", "0") or 0)
            except ValueError:
                etal_min, use_first = 0, 0
            if use_first:
                st["max_count"] = use_first
                st["et_al"] = self.et_al
                if etal_min:
                    st["no_et_al_below"] = etal_min
        return st

    # ---------- layout ----------
    def template(self) -> tuple[list[dict], dict]:
        bib = self.root.find(".//csl:bibliography", NS)
        if bib is None:
            raise ValueError("CSL 中没有 bibliography 定义")
        layout = bib.find("csl:layout", NS)
        if layout is None:
            raise ValueError("CSL 中没有 layout")
        tokens = self._flatten(layout, lead="")
        return tokens, self.style

    def _flatten(self, elem: ET.Element, lead: str = "") -> list[dict]:
        tag = elem.tag.split("}")[-1]
        if tag == "macro":
            out: list[dict] = []
            for child in elem:
                out.extend(self._flatten(child, lead if not out else ""))
            return out
        if tag == "layout":
            out = []
            first = True
            for child in elem:
                out.extend(self._flatten(child, lead if first else ""))
                if out:
                    first = False
            return out
        if tag == "group":
            delim = _attr(elem, "delimiter", "")
            groups: list[list[dict]] = []
            for child in elem:
                sub = self._flatten(child)
                if sub:
                    groups.append(sub)
            out: list[dict] = []
            for i, g in enumerate(groups):
                if i > 0:
                    lead2 = delim
                    if out and "lead" not in out[0]:
                        pass
                    # 把分隔符挂到该组第一个 token 上
                    g[0]["lead"] = lead2
                else:
                    if lead and "lead" not in g[0]:
                        g[0]["lead"] = lead
                out.extend(g)
            return out
        if tag == "choose":
            return self._flatten_choose(elem, lead)
        if tag == "text":
            macro = _attr(elem, "macro")
            if macro and macro in self.macros:
                sub = self._flatten(self.macros[macro])
                if sub and lead:
                    sub[0]["lead"] = lead
                return self._apply_text_attrs(elem, sub)
            var = _attr(elem, "variable")
            if var in VAR_MAP:
                t = _tok(VAR_MAP[var], lead=lead,
                         prefix=_attr(elem, "prefix"), suffix=_attr(elem, "suffix"),
                         strip=_attr(elem, "strip-periods") == "true",
                         **_style(elem))
                if var == "container-title" and _attr(elem, "form") == "short":
                    t["tag"] = "journal_abbr"
                return [t]
            term = _attr(elem, "term")
            if term:
                text = _TERM_TEXT.get(term, "")
                if text:
                    return [{"tag": "text", "text": _attr(elem, "prefix") + text + _attr(elem, "suffix"),
                             "lead": lead}]
            return []
        if tag == "names":
            var = _attr(elem, "variable")
            if var != "author":
                return []
            t = _tok("authors", lead=lead, prefix=_attr(elem, "prefix"),
                     suffix=_attr(elem, "suffix"), **_style(elem))
            return [t]
        if tag == "date":
            parts = [p.get("name") for p in elem.findall("csl:date-part", NS)]
            if "month" in parts or "day" in parts:
                tagid = "date"
            else:
                tagid = "year"
            return [_tok(tagid, lead=lead, prefix=_attr(elem, "prefix"),
                         suffix=_attr(elem, "suffix"), **_style(elem))]
        if tag == "number":
            var = _attr(elem, "variable")
            if var == "volume":
                return [_tok("volume", lead=lead, **_style(elem))]
            return []
        if tag == "label":
            return []
        return []

    def _apply_text_attrs(self, elem: ET.Element, tokens: list[dict]) -> list[dict]:
        if not tokens:
            return []
        prefix = _attr(elem, "prefix")
        suffix = _attr(elem, "suffix")
        st = _style(elem)
        if prefix:
            tokens[0]["prefix"] = prefix + tokens[0].get("prefix", "")
        if suffix:
            tokens[-1]["suffix"] = tokens[-1].get("suffix", "") + suffix
        if st:
            for t in tokens:
                t.update(st)
        return tokens

    def _flatten_choose(self, elem: ET.Element, lead: str) -> list[dict]:
        """期刊论文场景下求值：假设作者、标题、卷、页、DOI 均存在。"""
        for branch in elem:
            tag = branch.tag.split("}")[-1]
            if tag not in ("if", "else-if", "else"):
                continue
            if tag == "else":
                return self._flatten_inner(branch, lead)
            if self._cond_true(branch):
                return self._flatten_inner(branch, lead)
        return []

    def _flatten_inner(self, elem: ET.Element, lead: str) -> list[dict]:
        out: list[dict] = []
        for child in elem:
            out.extend(self._flatten(child, lead if not out else ""))
        return out

    def _cond_true(self, branch: ET.Element) -> bool:
        typ = _attr(branch, "type")
        var = _attr(branch, "variable")
        match = _attr(branch, "match", "all")
        ok = []
        if typ:
            ok.append("article-journal" in typ.split())
        if var:
            present = {"page", "volume", "issue", "DOI", "container-title", "title",
                       "author", "issued", "publisher"}
            ok.append(var in present)
        if not ok:
            return False
        return all(ok) if match == "all" else any(ok)


_TERM_TEXT = {
    "and": "and", "in": "In", "edition": "edition", "editor": "editor",
}


def parse_csl(xml_text: str) -> tuple[list[dict], dict]:
    return CslParser(xml_text).template()


def describe(tokens: list[dict]) -> str:
    """把模板渲染成便于人工核对的示意串。"""
    out = []
    for t in tokens:
        lead = t.get("lead", "")
        pre = t.get("prefix", "")
        suf = t.get("suffix", "")
        tag = t["tag"]
        if tag == "text":
            out.append(f"{lead}{pre}{t.get('text','')}{suf}")
            continue
        mark = tag.upper()
        if t.get("italic"):
            mark = f"<i>{mark}</i>"
        if t.get("bold"):
            mark = f"<b>{mark}</b>"
        out.append(f"{lead}{pre}{mark}{suf}")
    return "".join(out)
