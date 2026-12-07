import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.pdfmeta import CN_YEAR_PAGES, parse_chinese_header, read_pdf  # noqa: E402

tests = [
    "作物学报  ACTA  AGRONOMIC  SINICA  2026, 52(11): 3182 3201",
    "Hereditas (Beijing)  2026 年11 月, 48(11): 1098―1108",
    "Hereditas (Beijing)  2026 年10 月, 48(10): 951―953",
]
for s in tests:
    m = CN_YEAR_PAGES.search(s)
    print(f"{s}\n  -> {m.groups() if m else None}")

p = os.path.join(r"C:\Users\86182\Desktop\doubao创作", "本地文献库", "中文期刊样本", "作物学报_1.pdf")
info = read_pdf(p, max_pages=2)
print("\nparse_chinese_header:", parse_chinese_header(info.text))
for line in info.text.splitlines():
    if "卷" in line or "2026," in line or "No." in line or "SINICA" in line:
        print("  HIT:", repr(line))
