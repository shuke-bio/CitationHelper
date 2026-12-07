"""从《作物学报》《遗传》官网抓当期 PDF，作为中文刊解析样本。"""
import os
import re
import urllib.parse
import urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/126.0 Safari/537.36"}
OUT = os.path.join(r"C:\Users\86182\Desktop\doubao创作", "本地文献库", "中文期刊样本")


def get(url: str) -> str:
    req = urllib.request.Request(url, headers=UA)
    return urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "ignore")


def probe(name: str, url: str):
    print("=" * 60)
    print(name, url)
    try:
        html = get(url)
    except Exception as e:
        print("  FAIL:", e)
        return []
    print("  html length", len(html))
    kinds = set(re.findall(r'(downloadArticleFile\.do[^"\']*)', html))
    print("  download links found:", len(kinds))
    for k in list(kinds)[:3]:
        print("   sample:", urllib.parse.unquote(k)[:120])
    return re.findall(r'href="([^"]*downloadArticleFile\.do[^"]*)"', html)


targets = [
    ("作物学报", "http://zwxb.chinacrops.org/CN/0496-3490/current.shtml"),
    ("遗传", "http://www.chinagene.cn/CN/volumn/home.shtml"),
    ("遗传2", "http://www.chinagene.cn/CN/current.shtml"),
    ("遗传3", "http://www.chinagene.cn/"),
]

for name, url in targets:
    probe(name, url)
