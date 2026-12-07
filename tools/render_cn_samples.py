import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.authors import AuthorStyle  # noqa: E402
from core.formatter import OutputOptions, render_list  # noqa: E402
from core.pipeline import BuildOptions, build_reference  # noqa: E402
from core.templatelib import TemplateLibrary  # noqa: E402

OUT = os.path.join(r"C:\Users\86182\Desktop\doubao创作", "本地文献库", "中文期刊样本")
lib = TemplateLibrary()
ids = ["cn-hereditas", "cn-acta-agronomica", "gbt7714"]

for f in sorted(os.listdir(OUT)):
    if not f.endswith(".pdf"):
        continue
    p = os.path.join(OUT, f)
    print("\n" + "=" * 72)
    print("文件:", f)
    ref = build_reference(p, BuildOptions(use_network=False))
    print(f"  解析: {ref.title} | {ref.year} | {ref.journal} "
          f"{ref.volume}({ref.issue}): {ref.page_first}-{ref.page_last} | DOI {ref.doi}")
    print("  作者:", " / ".join(f"{a.family}{a.given}" for a in ref.authors))
    for tid in ids:
        tpl = lib.get(tid)
        if not tpl:
            print(f"   [{tid}] 模板不存在")
            continue
        style = AuthorStyle.from_dict(tpl.get("author_style"))
        lines = render_list([ref], tpl["template"], style, OutputOptions())
        print(f"   [{tpl['name']}] {lines[0]}")
