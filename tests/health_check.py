"""全面体检：引擎、模板、作者格式、富文本、RIS、边界情况。"""
from __future__ import annotations

import glob
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.authors import AuthorStyle, format_authors
from core.formatter import (OutputOptions, build_text, dedupe, render_ref,
                            render_list, sort_refs, to_html, to_plain, to_rtf)
from core.journaldb import abbreviate_journal
from core.models import Author, Reference
from core.pdfmeta import find_dois, parse_chinese_header
from core.pipeline import BuildOptions, build_paths
from core.ris import parse_noteexpress, parse_ris
from core.tags import TAG_MAP, tidy
from core.templatelib import TemplateLibrary

FAILS: list[str] = []


def check(name: str, cond: bool, detail: str = ""):
    if cond:
        print(f"  ✓ {name}")
    else:
        print(f"  ✗ {name}  {detail}")
        FAILS.append(f"{name} {detail}")


def check_authors():
    print("\n[1] 作者格式化")
    a3 = [Author("Smith", "John A."), Author("Jones", "Barbara"), Author("Wang", "Chun")]
    aspb = AuthorStyle.from_dict({"name_order": "family_first", "initial_dot": "none", "sep": ", "})
    check("ASPB 三位", format_authors(a3, aspb) == "Smith JA, Jones B, Wang C",
          format_authors(a3, aspb))
    wiley = AuthorStyle.from_dict({"name_order": "family_first", "initial_dot": "dot",
                                   "sep": ", ", "last_sep": " and "})
    out = format_authors(a3, wiley)
    check("Wiley 三位", out == "Smith, J.A., Jones, B. and Wang, C.", out)
    gbt = AuthorStyle.from_dict({"name_order": "family_first", "initial_dot": "space",
                                 "family_upper": True, "sep": ", ", "max_count": 3,
                                 "et_al": "et al.", "no_et_al_below": 4})
    many = [Author(f"Family{i}", "Given Name") for i in range(12)]
    out = format_authors(many, gbt)
    check("GB/T 12 位截断", out.endswith("et al.") and out.count(",") == 3, out)
    cn = AuthorStyle.from_dict({"sep": ", ", "cjk_sep": ", ", "max_count": 3,
                                "et_al_cjk": "等", "no_et_al_below": 4})
    cn_a = [Author("张三"), Author("李四"), Author("王五"), Author("赵六")]
    out = format_authors(cn_a, cn)
    check("中文 4 位截断", out == "张三, 李四, 王五, 等", out)
    one = AuthorStyle.from_dict({"sep": ", ", "last_sep": " and "})
    check("单作者不加 and", format_authors([Author("Smith", "J.")], one) == "Smith J",
          format_authors([Author("Smith", "J.")], one))
    two = AuthorStyle.from_dict({"last_sep": " and ", "oxford_comma": True})
    out = format_authors([Author("A"), Author("B")], two)
    check("两作者牛津逗号不生效", out == "A and B", out)


def check_tags():
    print("\n[2] 标点清理")
    cases = [
        ("空白括号", "Title (). Journal 182: 123.", "Title. Journal 182: 123."),
        ("空卷期", "Rice 18(1):.", "Rice 18(1)."),
        ("尾随冒号", "Plant J 101:", "Plant J 101"),
        ("重复逗号", "Smith,, Jones.", "Smith, Jones."),
        ("标点前空格", "Smith , Jones .", "Smith, Jones."),
        ("空方括号", "Title[] .", "Title."),
    ]
    for name, raw, want in cases:
        got = tidy(raw)
        check(name, got == want, f"got={got!r} want={want!r}")


def check_richtext():
    print("\n[3] 富文本输出")
    ref = Reference(title="NaCl & salt <stress>", authors=[Author("Smith", "J.")],
                    journal="Plant Physiol", year="2020", volume="182",
                    page_first="123", page_last="130")
    tpl = [{"tag": "authors"}, {"tag": "year", "lead": " ", "prefix": "(", "suffix": ")"},
           {"tag": "title", "lead": " "}, {"tag": "journal_abbr", "lead": ". ", "italic": True},
           {"tag": "volume", "lead": " ", "bold": True},
           {"tag": "pages", "lead": ": "}, {"tag": "text", "text": "."}]
    marked = render_ref(ref, tpl, AuthorStyle(), 1, 1, OutputOptions())
    plain = to_plain([marked])
    html = to_html([marked])
    rtf = to_rtf([marked])
    check("纯文本去标记", "\x01" not in plain and "\x03" not in plain, plain)
    check("HTML 转义", "&amp;" in html and "&lt;stress&gt;" in html, html[:120])
    check("HTML 有斜体", "<i>" in html and "<b>" in html, html[:160])
    check("RTF 结构", rtf.startswith("{\\rtf1") and rtf.endswith("}"), rtf[:40])
    check("RTF 中文转义", "\\u" in rtf or all(ord(ch) < 128 for ch in plain), rtf[-60:])
    check("纯文本内容完整", "Plant Physiol" in plain and "182" in plain, plain)


def check_ris():
    print("\n[4] RIS / 知网导入")
    ris = """TY  - JOUR
AU  - Smith, John A.
AU  - Jones, Barbara
TI  - Genome-wide association study of salt tolerance
JO  - Plant Physiology
PY  - 2020
VL  - 182
IS  - 3
SP  - 123
EP  - 130
DO  - 10.1104/pp.20.00001
ER  - 

TY  - JOUR
AU  - 张三
AU  - 李四
TI  - 水稻耐盐基因研究
JO  - 遗传
PY  - 2021
VL  - 43
IS  - 5
SP  - 401
EP  - 410
ER  - 
"""
    refs = parse_ris(ris)
    check("RIS 记录数", len(refs) == 2, str(len(refs)))
    check("RIS 标题", refs and refs[0].title.startswith("Genome-wide"), refs[0].title if refs else "")
    check("RIS 卷页", refs and refs[0].volume == "182" and refs[0].pages == "123-130",
          f"{refs[0].volume} {refs[0].pages}" if refs else "")
    check("RIS 作者", refs and len(refs[0].authors) == 2, str(len(refs[0].authors)) if refs else "")
    check("RIS 中文", refs and refs[1].language == "zh", refs[1].language if len(refs) > 1 else "")

    ne = """题名: 水稻耐盐性QTL定位
作者: 张三;李四;王五
来源: 作物学报
年: 2020
卷: 46
期: 3
页码: 123-130
"""
    r2 = parse_noteexpress(ne)
    check("知网格式", len(r2) == 1 and r2[0].journal == "作物学报", str(r2))
    check("知网作者", len(r2[0].authors) == 3, str(len(r2[0].authors)) if r2 else "")


def check_abbrev():
    print("\n[5] 期刊缩写")
    cases = {
        "Journal of Experimental Botany": "J. Exp. Bot.",
        "Plant Physiology": "Plant Physiol.",
        "Frontiers in Plant Science": "Front. Plant Sci.",
        "Nature Communications": "Nat. Commun.",
        "Scientific Reports": "Sci. Rep.",
        "Rice": "Rice",
        "作物学报": "Acta Agron. Sin.",
        "Journal of Integrative Plant Biology": "J. Integr. Plant Biol.",
    }
    for full, want in cases.items():
        got = abbreviate_journal(full)
        check(f"缩写 {full}", got == want, f"got={got!r}")


def check_chinese_parse():
    print("\n[6] 中文期刊页眉解析")
    text = "作物学报 2020, 46(3): 123-130\nACTA AGRONOMICA SINICA\n水稻耐盐性研究进展\n张三1 李四2 王五1"
    got = parse_chinese_header(text)
    check("识别刊名", got.get("journal") == "作物学报", str(got))
    check("识别年卷期页", got.get("year") == "2020" and got.get("volume") == "46"
          and got.get("issue") == "3" and got.get("page_first") == "123", str(got))


def check_doi():
    print("\n[7] DOI 识别")
    cases = [
        ("doi:10.1104/pp.20.00001", "10.1104/pp.20.00001"),
        ("https://doi.org/10.1186/s12284-020-00444-x", "10.1186/s12284-020-00444-x"),
        ("DOI: 10.3390/plants10061088.", "10.3390/plants10061088"),
        ("10.1016/j.cj.2020.01.005,", "10.1016/j.cj.2020.01.005"),
    ]
    for raw, want in cases:
        got = find_dois(raw)[0] if find_dois(raw) else ""
        check(f"DOI {raw[:28]}", got == want, f"got={got!r}")


def check_templates():
    print("\n[8] 模板库")
    lib = TemplateLibrary()
    check("模板数量", len(lib.items) >= 40, str(len(lib.items)))
    for g in lib.groups():
        check(f"分组 {g} 非空", bool(lib.by_group(g)), str(len(lib.by_group(g))))
    bad = []
    for t in lib.items:
        try:
            ref = Reference(title="T", authors=[Author("A")], journal=t.get("journal_full") or "J",
                            year="2020", volume="1", page_first="1", page_last="2")
            line = to_plain([render_ref(ref, t["template"], AuthorStyle.from_dict(t["author_style"]),
                                       1, 1, OutputOptions(), tpl_options=t.get("options"))])
            if not line or line.count("  ") > 0:
                bad.append((t["id"], line))
        except Exception as e:
            bad.append((t["id"], f"ERR {e}"))
    check("全部模板可渲染", not bad, str(bad[:3]))


def check_sort_dedupe():
    print("\n[9] 排序与去重")
    refs = [Reference(title="B", year="2021", authors=[Author("Zhang")], doi="10.1/b"),
            Reference(title="A", year="2020", authors=[Author("Wang")], doi="10.1/a"),
            Reference(title="C", year="2020", authors=[Author("Chen")], doi="10.1/a")]
    s = sort_refs(refs, "author")
    check("按作者排序", [r.first_author.family for r in s] == ["Chen", "Wang", "Zhang"],
          str([r.first_author.family for r in s]))
    out, removed = dedupe(refs)
    check("按 DOI 去重", len(out) == 2 and removed == 1, f"{len(out)} {removed}")


def check_real_pdfs():
    print("\n[10] 真实 PDF（离线解析）")
    files = sorted(glob.glob(r"C:\Users\86182\Desktop\doubao创作\本地文献库\一区文献库\**\*.pdf",
                             recursive=True))[:8]
    if not files:
        check("找到测试 PDF", False)
        return
    refs = build_paths(files, BuildOptions(use_network=False), workers=2)
    ok_title = sum(1 for r in refs if r.title and len(r.title) > 15)
    ok_doi = sum(1 for r in refs if r.doi)
    check("离线标题识别", ok_title >= len(refs) * 0.75, f"{ok_title}/{len(refs)}")
    check("离线 DOI 识别", ok_doi >= len(refs) * 0.85, f"{ok_doi}/{len(refs)}")


def main():
    for fn in (check_authors, check_tags, check_richtext, check_ris, check_abbrev,
               check_chinese_parse, check_doi, check_templates, check_sort_dedupe,
               check_real_pdfs):
        try:
            fn()
        except Exception:
            print(f"  !! {fn.__name__} 异常")
            traceback.print_exc()
            FAILS.append(fn.__name__)
    print("\n" + "=" * 70)
    print(f"失败项：{len(FAILS)}")
    for f in FAILS:
        print("  -", f)


if __name__ == "__main__":
    main()
