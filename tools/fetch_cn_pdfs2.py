"""分块流式抓取中文刊 PDF + 诊断《遗传》页面结构。"""
import os
import re
import urllib.parse
import urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/126.0 Safari/537.36"}
OUT = os.path.join(r"C:\Users\86182\Desktop\doubao创作", "本地文献库", "中文期刊样本")
os.makedirs(OUT, exist_ok=True)


def fetch_stream(url, path, referer="", label=""):
    h = dict(UA)
    if referer:
        h["Referer"] = referer
    try:
        r = urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=25)
    except Exception as e:
        print(f"  {label} open fail: {e}")
        return 0
    size = 0
    try:
        with open(path, "wb") as f:
            while True:
                chunk = r.read(65536)
                if not chunk:
                    break
                f.write(chunk)
                size += len(chunk)
    except Exception as e:
        print(f"  {label} read break at {size//1024}KB: {e}")
    head = open(path, "rb").read(5)
    print(f"  {label} -> {size//1024} KB head={head}")
    if not head.startswith(b"%PDF"):
        os.remove(path)
        return 0
    return size


def page_text(url):
    try:
        r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=25)
        return r.read().decode("utf-8", "ignore")
    except Exception as e:
        print("   page fail", url, e)
        return ""


print("== 作物学报 分块下载 ==")
ref = "http://zwxb.chinacrops.org/CN/0496-3490/current.shtml"
for i, aid in enumerate([18579, 18563, 18581, 18575], 1):
    url = f"http://zwxb.chinacrops.org/CN/article/downloadArticleFile.do?attachType=PDF&id={aid}"
    fetch_stream(url, os.path.join(OUT, f"作物学报_{i}.pdf"), ref, f"作物学报_{i}")

print("\n== 遗传 页面结构 ==")
for vol in (420, 419, 418):
    u = f"http://www.chinagene.cn/CN/volumn/volumn_{vol}.shtml"
    html = page_text(u)
    print(f"  volumn_{vol}: {len(html)} chars")
    if not html:
        continue
    dls = re.findall(r'href="([^"]*(?:download|\.pdf|attachType)[^"]*)"', html)
    print("    下载类链接:", len(dls), dls[:4])
    abs_ = re.findall(r'href="([^"]*(?:abstract|/CN/10\.)[^"]*)"', html)
    print("    摘要链接:", len(abs_), abs_[:3])
    if dls:
        for i, l in enumerate(dls[:3], 1):
            url = urllib.parse.urljoin(u, l)
            url = url.replace("attachType=PSFJ", "attachType=PDF")
            fetch_stream(url, os.path.join(OUT, f"遗传_{i}.pdf"), u, f"遗传_{i}")
        break

print("\n最终目录:")
for f in sorted(os.listdir(OUT)):
    print(" ", f, os.path.getsize(os.path.join(OUT, f)) // 1024, "KB")
