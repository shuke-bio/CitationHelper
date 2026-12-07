"""下载《作物学报》《遗传》当期 PDF。"""
import os
import re
import urllib.parse
import urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/126.0 Safari/537.36"}
OUT = os.path.join(r"C:\Users\86182\Desktop\doubao创作", "本地文献库", "中文期刊样本")
os.makedirs(OUT, exist_ok=True)


def get(url, referer=""):
    h = dict(UA)
    if referer:
        h["Referer"] = referer
    return urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=60).read()


def save(data, path):
    if len(data) < 20000 or not data[:5].startswith(b"%PDF"):
        print("   not a pdf, skip:", len(data), data[:12])
        return False
    with open(path, "wb") as f:
        f.write(data)
    print(f"   saved {os.path.basename(path)} {len(data)//1024} KB")
    return True


print("== 作物学报 ==")
ids = [18579, 18563, 18581, 18575, 18578]
for i, aid in enumerate(ids[:4], 1):
    url = f"http://zwxb.chinacrops.org/CN/article/downloadArticleFile.do?attachType=PDF&id={aid}"
    try:
        data = get(url, "http://zwxb.chinacrops.org/CN/0496-3490/current.shtml")
    except Exception as e:
        print("   fail", aid, e)
        continue
    save(data, os.path.join(OUT, f"作物学报_{i}.pdf"))

print("== 遗传 ==")
for page in ("http://www.chinagene.cn/CN/volumn/volumn_420.shtml",
             "http://www.chinagene.cn/CN/volumn/volumn_419.shtml"):
    try:
        html = get(page).decode("utf-8", "ignore")
    except Exception as e:
        print("   page fail", e)
        continue
    links = re.findall(r'href="([^"]*downloadArticleFile\.do[^"]*)"', html)
    print(f"   {page} links={len(links)}")
    if not links:
        continue
    for i, l in enumerate(links[:3], 1):
        url = urllib.parse.urljoin(page, l)
        if "attachType=" not in url:
            url += "&attachType=PDF"
        url = re.sub(r"attachType=PSFJ", "attachType=PDF", url)
        try:
            data = get(url, page)
        except Exception as e:
            print("   dl fail", e)
            continue
        save(data, os.path.join(OUT, f"遗传_{i}.pdf"))
    break

print("\n目录:", OUT)
for f in sorted(os.listdir(OUT)):
    print(" ", f, os.path.getsize(os.path.join(OUT, f)) // 1024, "KB")
