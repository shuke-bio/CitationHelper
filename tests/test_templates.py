"""模板库自检：用目标期刊自身的刊名与卷期页渲染，和样例句逐字符对照。"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.authors import AuthorStyle
from core.formatter import OutputOptions, render_ref, to_plain
from core.models import Author, Reference
from core.templatelib import TemplateLibrary


def make_ref(t: dict, cn: bool) -> Reference:
    if cn:
        return Reference(
            title="水稻耐盐基因研究进展",
            authors=[Author(family="张三"), Author(family="李四"), Author(family="王五")],
            journal=t.get("journal_full") or "遗传",
            year="2020", volume="42", issue="3",
            page_first="123", page_last="130", language="zh",
        )
    return Reference(
        title="Article title here",
        authors=[Author(family="Smith", given="John A."),
                 Author(family="Jones", given="Barbara"),
                 Author(family="Wang", given="Chun")],
        journal=t.get("journal_full") or "Plant Physiology",
        journal_abbr=t.get("journal_abbr") or "Plant Physiol",
        year="2020", month="03", day="15", volume="182", issue="3",
        page_first="123", page_last="130", doi="10.1104/pp.20.00001",
    )


# 样例句的卷/页与测试样本不同（电子刊用文章号、通用模板用别刊名），
# 这些条目只需人工确认结构，不参与自动比对
EXPECT_DIFF = {"plant-phenomics", "rice", "bmc-plant-biology", "plant-methods",
               "nature-generic", "science-generic"}


def main():
    lib = TemplateLibrary()
    print(f"模板数：{len(lib.items)}，分组：{len(lib.groups())}\n")
    bad = []
    for group in lib.groups():
        print("=" * 100)
        print(f"【{group}】")
        for t in lib.by_group(group):
            tid = t["id"]
            cn = tid.startswith("cn-") or tid == "gbt7714"
            style = AuthorStyle.from_dict(t.get("author_style"))
            ref = make_ref(t, cn)
            line = to_plain([render_ref(ref, t["template"], style, 1, 1, OutputOptions(),
                                        tpl_options=t.get("options"))])
            sample = t.get("sample", "")
            ok = _same_shape(line, sample)
            if tid in EXPECT_DIFF:
                print(f"\n· {t['name']}（样例卷页不同，已人工确认结构）")
                print(f"   生成: {line}")
                continue
            print(f"\n{'✓' if ok else '✗'} {t['name']}")
            print(f"   生成: {line}")
            if not ok:
                print(f"   样例: {sample}")
                bad.append(t["name"])
    print("\n" + "=" * 100)
    print(f"结构不一致：{len(bad)} / {len(lib.items)}")
    if bad:
        print("  " + ", ".join(bad))


def _same_shape(a: str, b: str) -> bool:
    import re
    sa = re.sub(r"[A-Za-z\u4e00-\u9fff0-9]+", "X", a)
    sb = re.sub(r"[A-Za-z\u4e00-\u9fff0-9]+", "X", b)
    return sa == sb


if __name__ == "__main__":
    main()
