import json, urllib.request, collections
UA = {"User-Agent": "Mozilla/5.0"}
allp = []
for page in range(1, 40):
    try:
        b = urllib.request.urlopen(urllib.request.Request(f"https://vallejocolors.com/products.json?limit=250&page={page}", headers=UA), timeout=60).read()
    except Exception as e:
        print("ERR", page, e); break
    ps = json.loads(b).get("products", [])
    if not ps: break
    allp += ps
print("TOTAL", len(allp))
print("TYPES", collections.Counter(p.get("product_type") for p in allp).most_common(60))
print("VENDORS", collections.Counter(p.get("vendor") for p in allp).most_common(10))
for p in allp[:12]:
    v = (p.get("variants") or [{}])[0]
    print("EJ", json.dumps({"title": p["title"], "type": p.get("product_type"), "tags": p.get("tags")[:12], "sku": v.get("sku"), "handle": p["handle"], "opts": [o.get("name") for o in p.get("options", [])], "nvar": len(p.get("variants", [])), "img": len(p.get("images", []))}, ensure_ascii=False))
tm = [p for p in allp if "77.1" in json.dumps(p.get("variants"))][:3]
for p in tm:
    print("TMM", p["title"], [(v.get("sku"), v.get("title")) for v in p["variants"][:4]], p.get("product_type"), p.get("tags")[:10])
gc = [p for p in allp if "72.005" in json.dumps(p.get("variants")) or "Moon Yellow" in p["title"]][:3]
for p in gc:
    print("GC", p["title"], [(v.get("sku"), v.get("title")) for v in p["variants"][:4]], p.get("product_type"), p.get("tags")[:15])
