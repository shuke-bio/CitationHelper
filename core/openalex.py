# -*- coding: utf-8 -*-
"""OpenAlex 页码补全。

Crossref 的部分记录只给首页（page="1618"），缺终止页；
OpenAlex 的 biblio 含独立 first_page / last_page，可用于权威补全。
仅按 DOI 精确查询，不做标题模糊匹配，避免补错文献。
"""
from __future__ import annotations

import json
import urllib.request

API = "https://api.openalex.org/works/doi:"


def fetch_biblio(doi: str) -> dict:
    """返回 {"volume":…, "issue":…, "first_page":…, "last_page":…}；失败返回空 dict。"""
    if not doi:
        return {}
    try:
        req = urllib.request.Request(
            API + doi,
            headers={"User-Agent": "CitationAssistant/1.8"},
        )
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.load(resp)
        return data.get("biblio") or {}
    except Exception:
        return {}
