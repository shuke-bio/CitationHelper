import urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/126.0 Safari/537.36"}


def head(url, referer=""):
    h = dict(UA)
    if referer:
        h["Referer"] = referer
    try:
        r = urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=40)
        data = r.read(2000)
        print(f"{url}\n  -> {r.status} {r.headers.get('Content-Type')} {len(data)}B head={data[:20]}")
    except Exception as e:
        print(f"{url}\n  -> FAIL {e}")


print("== 作物学报 attachType 试验 ==")
for at in ("PDF", "PSFJ", "psfj"):
    head(f"http://zwxb.chinacrops.org/CN/article/downloadArticleFile.do?attachType={at}&id=18579",
         "http://zwxb.chinacrops.org/CN/0496-3490/current.shtml")

print("\n== 遗传 期刊页 ==")
for u in ("http://www.chinagene.cn/CN/volumn/volumn_420.shtml",
          "http://www.chinagene.cn/CN/volumn/volumn_419.shtml"):
    head(u)
