import json
import os
import sys

p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "templates.json")
d = json.load(open(p, encoding="utf-8"))
print("top type:", type(d).__name__, "len", len(d))
if isinstance(d, dict):
    print("keys:", list(d)[:8])
    items = d.get("templates") or d.get("journals") or []
else:
    items = d
print("count:", len(items))
from collections import Counter
groups = Counter()
for t in items:
    groups[t.get("group") or t.get("category") or "-"] += 1
for g, n in groups.items():
    print(f"[{g}] {n}")
print()
for t in items:
    print(f"{t.get('key',''):24s} | {t.get('name','')[:44]:44s} | {t.get('group','-')}")
