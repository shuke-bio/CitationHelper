import os
import re
import urllib.parse
import urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/126.0 Safari/537.36"}


def get(url, referer=""):
    h = dict(UA)
    if referer:
        h["Referer"] = referer
    return urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=40).read()


print("=== 作物学报：所有下载链接 ===")
html = get("http://zwxb.chinacrops.org/CN/0496-3490/current.shtml").decode("utf-8", "ignore")
for m in re.finditer(r'href="([^"]*downloadArticleFile\.do[^"]*)"', html):
    print(" ", urllib.parse.unquote(m.group(1)))

print("\n=== 作物学报：一小段 HTML 上下文 ===")
i = html.find("downloadArticleFile.do")
print(html[max(0, i - 600):i + 300].replace("\n", " ")[:900])

print("\n=== 已下载的 3KB 文件内容开头 ===")
p = os.path.join(r"C:\Users\86182\Desktop\doubao创作", "本地文献库", "中文期刊样本", "作物学报_1.pdf")
with open(p, "rb") as f:
    head = f.read(400)
print(head[:300])

print("\n=== 遗传 volumn_420 页面链接类型 ===")
ih = get("http://www.chinagene.cn/volumn/volumn_420.shtml").decode("utf-8", "ignore")
print("len", len(ih))
kinds = re.findall(r'href="([^"]*(?:download|pdf|PDF)[^"]*)"', ih)
for k in kinds[:10]:
    print(" ", urllib.parse.unquote(k))
print("abstract links:", len(re.findall(r'/CN/(?:10\.|abstract)', ih)))
j = ih.find("download")
print("context:", ih[max(0, j - 400):j + 200].replace("\n", " ")[:600] if j > 0 else "no download keyword")
