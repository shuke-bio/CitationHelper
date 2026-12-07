"""校验作者截断规则：12 位作者 vs 3 位作者。"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.authors import AuthorStyle, format_authors
from core.models import Author

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
items = json.load(open(os.path.join(root, "data", "templates.json"), encoding="utf-8"))["templates"]

A12 = [Author(f"Author{i:02d}", "J.") for i in range(1, 13)]
A3 = A12[:3]

KEYS = ["plant-cell", "plant-physiology", "new-phytologist", "molecular-plant",
        "the-plant-journal", "plant-biotechnology-journal", "plant-cell-and-environment",
        "journal-of-experimental-botany", "annals-of-botany", "pest-management-science",
        "science-china-life-sciences", "frontiers-in-plant-science", "bmc-plant-biology",
        "cn-acta-agronomica", "gbt7714"]

byid = {t["id"]: t for t in items}
for k in KEYS:
    t = byid.get(k)
    if not t:
        print(f"{k:34s} MISSING")
        continue
    st = AuthorStyle.from_dict(t.get("author_style"))
    s12 = format_authors(A12, st)
    s3 = format_authors(A3, st)
    print(f"{k:34s} 12人 -> {s12}")
    print(f"{'':34s}  3人 -> {s3}")
