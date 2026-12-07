"""用真实中文期刊 PDF 验证解析链路。"""
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.pdfmeta import read_pdf  # noqa: E402
from core.pipeline import build_reference, BuildOptions  # noqa: E402

OUT = os.path.join(r"C:\Users\86182\Desktop\doubao创作", "本地文献库", "中文期刊样本")
files = sorted(glob.glob(os.path.join(OUT, "*.pdf")))
print("样本数:", len(files))

for f in files:
    print("\n" + "=" * 70)
    print(os.path.basename(f), os.path.getsize(f) // 1024, "KB")
    info = read_pdf(f, max_pages=2)
    print("  页数:", info.page_count, " 文本长度:", info.text_len, " DOI:", info.doi or "-")
    print("  guess:", info.guess)
    print("  --- 首页前 500 字 ---")
    print("  " + info.text[:500].replace("\n", " | "))

    ref = build_reference(f, BuildOptions())
    d = vars(ref)
    for k in ("title", "authors", "year", "journal", "volume", "issue",
              "page_first", "page_last", "doi", "language", "source"):
        v = d.get(k)
        if isinstance(v, list):
            v = " ".join(getattr(a, "family", "") + getattr(a, "given", "") for a in v) if v and hasattr(v[0], "family") else v
        print(f"  {k}: {v}")
