"""快速验证：PDF -> 首页文本 -> DOI -> Crossref 元数据。"""
import glob
import json
import os
import re
import sys
import urllib.request

import fitz  # PyMuPDF

DOI_RE = re.compile(r"10\.\d{4,9}/[^\s\"<>,;)\]\}]+", re.I)


def page_text(pdf, n=2):
    doc = fitz.open(pdf)
    out = []
    for i in range(min(n, doc.page_count)):
        out.append(doc[i].get_text("text"))
    meta = doc.metadata or {}
    doc.close()
    return "\n".join(out), meta


def clean_doi(s):
    s = s.rstrip(".,;:)）]")
    # 去掉常见的尾部粘连
    s = re.split(r"(?i)(?:https?://|doi:)", s)[0].strip()
    return s


def find_doi(text):
    # 优先找声明行
    for line in text.splitlines():
        if re.search(r"(doi|DOI)", line):
            m = DOI_RE.search(line)
            if m:
                return clean_doi(m.group(0))
    m = DOI_RE.search(text)
    return clean_doi(m.group(0)) if m else ""


def crossref(doi):
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="")
    req = urllib.request.Request(url, headers={"User-Agent": "CiteForge/1.0 (mailto:test@example.com)"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read())["message"]


if __name__ == "__main__":
    base = r"C:\Users\86182\Desktop\doubao创作\本地文献库\一区文献库"
    files = glob.glob(os.path.join(base, "**", "*.pdf"), recursive=True)[:8]
    ok = 0
    for f in files:
        name = os.path.basename(f)[:50]
        text, meta = page_text(f)
        doi = find_doi(text)
        print("=" * 70)
        print("FILE:", name)
        print("META:", {k: v for k, v in meta.items() if v})
        print("DOI:", doi or "NOT FOUND")
        if doi:
            try:
                m = crossref(doi)
                authors = m.get("author", [])
                print("  title :", (m.get("title") or [""])[0])
                print("  journal:", (m.get("container-title") or [""])[0],
                      "| short:", m.get("short-container-title"))
                print("  vol/iss/pg:", m.get("volume"), m.get("issue"),
                      m.get("page"), "| artno:", m.get("article-number"))
                print("  date:", m.get("published", {}).get("date-parts"))
                print("  authors:", len(authors), [a.get("family") for a in authors[:3]])
                ok += 1
            except Exception as e:
                print("  Crossref ERR:", e)
    print(f"\nDOI found {ok}/{len(files)}")
