"""用 citeproc 引擎渲染 CSL，得到每刊的真实参考文献格式，用于核对模板。"""
from __future__ import annotations

import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

SAMPLE = {
    "id": "ref1",
    "type": "article-journal",
    "title": "Article title here",
    "container-title": "Plant Physiology",
    "container-title-short": "Plant Physiol",
    "volume": "182",
    "issue": "3",
    "page": "123-130",
    "DOI": "10.1104/pp.20.00001",
    "author": [
        {"family": "Smith", "given": "John A."},
        {"family": "Jones", "given": "Barbara"},
        {"family": "Wang", "given": "Chun"},
    ],
    "issued": {"date-parts": [[2020, 3, 15]]},
    "publisher": "American Society of Plant Biologists",
    "publisher-place": "Rockville",
}


def render(csl_path: str) -> str:
    from citeproc import CitationStylesStyle, CitationStylesBibliography, Citation, CitationItem, formatter
    from citeproc.source.json import CiteProcJSON

    data = dict(SAMPLE)
    src = CiteProcJSON([data])
    style = CitationStylesStyle(csl_path, validate=False)
    bib = CitationStylesBibliography(style, src, formatter.plain)
    bib.register(Citation([CitationItem("ref1")]))
    items = bib.bibliography()
    if not items:
        return ""
    entry = items[0]
    return str(entry)


if __name__ == "__main__":
    d = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "csl")
    for p in sorted(glob.glob(os.path.join(d, "*.csl"))):
        name = os.path.basename(p)[:-4]
        try:
            out = render(p)
            print(f"{name:45s} | {out}")
        except Exception as e:
            print(f"{name:45s} | ERROR {type(e).__name__}: {e}")
