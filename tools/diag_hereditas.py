import re
import urllib.parse
import urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/126.0 Safari/537.36"}


def get(url, referer=""):
    h = dict(UA)
    if referer:
        h["Referer"] = referer
    return urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30).read().decode("utf-8", "ignore")


for u in ("http://www.chinagene.cn/CN/volumn/volumn_420.shtml",
          "http://www.chinagene.cn/CN/volumn/volumn_419.shtml",
          "http://www.chinagene.cn/CN/volumn/current.shtml"):
    try:
        html = get(u)
    except Exception as e:
        print(u, "FAIL", e)
        continue
    print(f"\n{u}  len={len(html)}")
    dls = re.findall(r'href="([^"]*(?:downloadArticleFile|\.pdf|attachType)[^"]*)"', html)
    print("  下载链接:", len(dls))
    for d in dls[:5]:
        print("   ", urllib.parse.unquote(d))
    if dls:
        break
    # 打印含 "pdf" 的上下文
    low = html.lower()
    for kw in ("pdf", "attachtype"):
        i = low.find(kw)
        if i > 0:
            print(f"   [{kw}] ...", html[max(0, i - 250):i + 150].replace("\n", " "))
            break
