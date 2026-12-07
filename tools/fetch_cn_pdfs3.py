"""带 Cookie 会话下载中文刊 PDF。"""
import http.cookiejar
import os
import urllib.request

OUT = os.path.join(r"C:\Users\86182\Desktop\doubao创作", "本地文献库", "中文期刊样本")
os.makedirs(OUT, exist_ok=True)

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")
HEAD = {
    "User-Agent": UA,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Accept-Encoding": "identity",
    "Connection": "keep-alive",
}

jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))


def warm(base, path):
    try:
        req = urllib.request.Request(base + path, headers=HEAD)
        opener.open(req, timeout=30).read(512)
        print(f"  warm ok {base} cookies={len(jar)}")
    except Exception as e:
        print("  warm fail", e)


def dl(url, path, referer, label):
    try:
        req = urllib.request.Request(url, headers={**HEAD, "Referer": referer})
        r = opener.open(req, timeout=60)
        size = 0
        with open(path, "wb") as f:
            while True:
                b = r.read(65536)
                if not b:
                    break
                f.write(b)
                size += len(b)
        head = open(path, "rb").read(5)
        print(f"  {label}: {size//1024} KB head={head}")
        if not head.startswith(b"%PDF"):
            os.remove(path)
            return False
        return True
    except Exception as e:
        print(f"  {label} fail: {e}")
        if os.path.exists(path) and os.path.getsize(path) == 0:
            os.remove(path)
        return False


print("== 遗传 ==")
warm("https://www.chinagene.cn", "/CN/volumn/volumn_420.shtml")
for i, aid in enumerate([6706, 6695, 6705, 6704], 1):
    dl(f"https://www.chinagene.cn/CN/article/downloadArticleFile.do?attachType=PDF&id={aid}",
       os.path.join(OUT, f"遗传_{i}.pdf"),
       "https://www.chinagene.cn/CN/volumn/volumn_420.shtml", f"遗传_{i}")

print("== 作物学报 ==")
warm("http://zwxb.chinacrops.org", "/CN/0496-3490/current.shtml")
for i, aid in enumerate([18579, 18563], 1):
    dl(f"http://zwxb.chinacrops.org/CN/article/downloadArticleFile.do?attachType=PDF&id={aid}",
       os.path.join(OUT, f"作物学报_{i}.pdf"),
       "http://zwxb.chinacrops.org/CN/0496-3490/current.shtml", f"作物学报_{i}")

print("\n目录:")
for f in sorted(os.listdir(OUT)):
    print(" ", f, os.path.getsize(os.path.join(OUT, f)) // 1024, "KB")
