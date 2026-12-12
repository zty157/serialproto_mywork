import json, sys, urllib.parse, urllib.request
kw = " ".join(sys.argv[1:])
url = "https://easyeda.com/api/eda/product/list?keyword=" + urllib.parse.quote(kw)
req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
d = json.load(urllib.request.urlopen(req, timeout=25))
pl = d.get("result",{}).get("productList",[])
print(f"== {kw}: {d.get('result',{}).get('total')} total")
for p in pl[:12]:
    price = p.get("price") or []
    p1 = price[0][1] if price else "-"
    print(f"{p['number']:>10} | {p.get('mpn',''):28.28} | {p.get('package',''):22.22} | stk {p.get('stock',0):>7} | ¥{p1:>7} | {p.get('manufacturer','')}")
