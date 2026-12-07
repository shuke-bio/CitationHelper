"""引擎批量测试：真实 PDF -> 文献记录 -> 引用文本。"""
from __future__ import annotations

import glob
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.formatter import OutputOptions, render_ref, build_text
from core.authors import AuthorStyle
from core.pipeline import BuildOptions, build_paths

PDF_DIR = r"C:\Users\86182\Desktop\doubao创作\本地文献库\一区文献库"



def sample_pdfs(n: int = 30) -> list[str]:
    files = glob.glob(os.path.join(PDF_DIR, "**", "*.pdf"), recursive=True)
    files.sort()
    random.seed(7)
    return random.sample(files, min(n, len(files)))


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    files = sample_pdfs(n)
    t0 = time.time()
    refs = build_paths(files, BuildOptions(), on_progress=lambda i, t, f: print(f"[{i}/{t}] {f[:50]}"))
    dt = time.time() - t0
    print(f"\n耗时 {dt:.1f}s  平均 {dt/max(len(files),1):.2f}s/篇\n")

    stats = {"total": len(refs), "doi": 0, "crossref": 0, "has_authors": 0,
             "has_vol": 0, "has_pages": 0, "has_year": 0, "has_journal": 0, "low": 0}
    for r in refs:
        stats["doi"] += bool(r.doi)
        stats["crossref"] += r.source == "crossref"
        stats["has_authors"] += bool(r.authors)
        stats["has_vol"] += bool(r.volume)
        stats["has_pages"] += bool(r.pages)
        stats["has_year"] += bool(r.year)
        stats["has_journal"] += bool(r.journal)
        stats["low"] += r.confidence == "low"
    print("字段完整率：")
    for k, v in stats.items():
        if k == "total":
            print(f"  样本 {v}")
        else:
            print(f"  {k:14s} {v}/{stats['total']}  ({v/stats['total']*100:.0f}%)")

    print("\n" + "=" * 80)
    style = AuthorStyle.preset("aspb")
    opt = OutputOptions()
    # Plant Cell 风格模板
    tpl_pc = [
        {"tag": "authors"}, {"tag": "period"}, {"tag": "lparen"}, {"tag": "year"},
        {"tag": "rparen"}, {"tag": "period"}, {"tag": "space"}, {"tag": "title"},
        {"tag": "period"}, {"tag": "space"}, {"tag": "journal_abbr", "italic": True},
        {"tag": "space"}, {"tag": "volume"}, {"tag": "colon"}, {"tag": "space"},
        {"tag": "pages"}, {"tag": "period"},
    ]
    tpl_gbt = [
        {"tag": "index"}, {"tag": "period"}, {"tag": "space"}, {"tag": "authors"},
        {"tag": "period"}, {"tag": "space"}, {"tag": "title"}, {"tag": "type_mark"},
        {"tag": "period"}, {"tag": "space"}, {"tag": "journal"}, {"tag": "comma"},
        {"tag": "year"}, {"tag": "comma"}, {"tag": "volume"}, {"tag": "lparen"},
        {"tag": "issue"}, {"tag": "rparen"}, {"tag": "colon"}, {"tag": "space"},
        {"tag": "pages"}, {"tag": "period"},
    ]
    lines = []
    for i, r in enumerate(refs[:12], 1):
        line = render_ref(r, tpl_pc, style, i, len(refs), opt)
        lines.append(line)
    print(build_text(lines))
    print("\n--- GB/T 7714 风格 ---")
    gbt_style = AuthorStyle.preset("gbt7714")
    lines2 = [render_ref(r, tpl_gbt, gbt_style, i, len(refs), opt) for i, r in enumerate(refs[:6], 1)]
    print(build_text(lines2))

    print("\n--- 需要人工核对的条目 ---")
    for r in refs:
        if r.warnings or r.confidence != "high":
            print(f"[{r.confidence}] {r.filename[:60]} -> {r.title[:60]} | warn={r.warnings}")


if __name__ == "__main__":
    main()
