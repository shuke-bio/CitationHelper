import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.crossref import search_by_title  # noqa: E402

tests = [
    "植物SUVH 基因家族表观遗传调控机制与生物学功能研究进展",
    "P2X7R/NLRP3 通路对自闭症谱系障碍小鼠行为及神经线粒体功能的影响",
]
for t in tests:
    print("=" * 60)
    print("查询:", t)
    r = search_by_title(t)
    if not r:
        print("  未命中")
        continue
    for k in ("title", "journal", "year", "volume", "issue", "page_first", "page_last", "doi"):
        print(f"  {k}: {getattr(r, k, '')}")
