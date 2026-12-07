import json
import os

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
data = json.load(open(os.path.join(root, "data", "templates.json"), encoding="utf-8"))
print("top type:", type(data).__name__)
if isinstance(data, dict):
    for k, v in data.items():
        print(" key:", k, "->", type(v).__name__, len(v) if hasattr(v, "__len__") else "")

list_key = None
if isinstance(data, dict):
    for k, v in data.items():
        if isinstance(v, list) and v and isinstance(v[0], dict):
            list_key = k
            break
items = data[list_key] if list_key else (data if isinstance(data, list) else [])
print("list key:", list_key, "count:", len(items))

print(f"{'id':40s} {'n':>3s} {'etal':5s} {'order':6s} {'dot':5s} {'sep':6s}")
for t in items:
    a = t.get("author_style") or {}
    print(f"{t['id'][:40]:40s} {str(a.get('max_count')):>3s} {str(a.get('et_al')):5s} "
          f"{str(a.get('name_order')):6s} {str(a.get('initial_dot')):5s} {str(a.get('sep')):6s}")
