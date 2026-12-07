import json
import urllib.error
import urllib.parse
import urllib.request

UA = {"User-Agent": "litcite/1.0 (mailto:test@example.com)"}
API = "https://api.crossref.org/works"


def try_url(label, url):
    print("\n" + "=" * 50)
    print(label)
    print(url[:180])
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=25) as r:
            data = json.loads(r.read().decode())
            items = data["message"]["items"]
            print("  OK items:", len(items))
            if items:
                print("  title:", items[0].get("title"))
    except urllib.error.HTTPError as e:
        body = e.read()[:300].decode("utf-8", "ignore")
        print("  HTTP", e.code, body)
    except Exception as e:
        print("  ERR", e)


try_url("英文 + select", f"{API}?query.bibliographic={urllib.parse.quote('rice salt tolerance GWAS')}&rows=2"
        f"&select=DOI,title,author,container-title,short-container-title,volume,issue,page,"
        f"article-number,published,published-print,issued,type,publisher,language")
try_url("英文 无 select", f"{API}?query.bibliographic={urllib.parse.quote('rice salt tolerance GWAS')}&rows=2")
try_url("中文", f"{API}?query.bibliographic={urllib.parse.quote('植物SUVH基因家族表观遗传调控研究进展')}&rows=2")
try_url("中文 无 select", f"{API}?query.bibliographic={urllib.parse.quote('植物SUVH基因家族表观遗传调控研究进展')}&rows=2")
