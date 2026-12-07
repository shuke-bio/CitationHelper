import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.pdfmeta import read_pdf  # noqa: E402

OUT = os.path.join(r"C:\Users\86182\Desktop\doubao创作", "本地文献库", "中文期刊样本")
for name in sys.argv[1:]:
    p = os.path.join(OUT, name)
    info = read_pdf(p, max_pages=2)
    print("=" * 60)
    print(name)
    print("--- 全文 ---")
    print(info.text)
