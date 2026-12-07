import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.authors import AuthorStyle
from core.formatter import render_ref
from core.models import Author, Reference
from core.templatelib import TemplateLibrary

lib = TemplateLibrary()

ref = Reference(title="水稻萌发期耐盐性全基因组关联分析",
                authors=[Author("张三"), Author("李四"), Author("王五"), Author("赵六")],
                journal="作物学报", year="2020", volume="46", issue="3",
                page_first="123", page_last="130", language="zh", type="J")

for tid in ("cn-acta-agronomica", "cn-hereditas", "gbt7714", "plant-cell"):
    tpl = lib.get(tid)
    if not tpl:
        print(tid, "MISSING")
        continue
    line = render_ref(ref, tpl["template"], AuthorStyle.from_dict(tpl["author_style"]),
                      1, 1, tpl_options=tpl.get("options"))
    has_italic = "\x01" in line
    plain = line.replace("\x01", "").replace("\x02", "").replace("\x03", "").replace("\x04", "")
    print(f"{tid:22s} italic={has_italic}  {plain}")
