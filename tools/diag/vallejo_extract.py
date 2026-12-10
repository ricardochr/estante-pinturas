"""Colores de las muestras de las cartas de Vallejo: rectángulo relleno con el código justo debajo."""
import collections, glob, json, re
import fitz
CODE = re.compile(r"^\(?(7\d\.\d{3})[\).,:;]*$")

def to_rgb(fill):
    if fill is None:
        return None
    if len(fill) == 4:  # CMYK
        c, m, y, k = fill
        return tuple((1 - min(1, v * (1 - k) + k)) for v in (c, m, y))
    if len(fill) == 1:
        return (fill[0],) * 3
    return tuple(fill)

hits = collections.defaultdict(list)
for f in sorted(glob.glob("/tmp/vpdf/*.pdf")):
    d = fitz.open(f)
    name = f.split("/")[-1]
    for pi, pg in enumerate(d):
        words = [w for w in pg.get_text("words") if CODE.match(w[4])]
        if not words:
            continue
        rects = []
        for dr in pg.get_drawings():
            rgb = to_rgb(dr.get("fill"))
            r = dr["rect"]
            if rgb is None or not (12 <= r.width <= 80 and 10 <= r.height <= 60):
                continue
            rects.append((r, rgb))
        for w in words:
            code = CODE.match(w[4]).group(1)
            best = None
            for r, rgb in rects:
                gap = w[1] - r.y1
                if -4 <= gap <= 8 and abs(w[0] - r.x0) <= 7 and r.x1 > w[0]:
                    score = abs(gap) + abs(w[0] - r.x0)
                    if best is None or score < best[0]:
                        best = (score, rgb)
            if best:
                hx = "#%02X%02X%02X" % tuple(round(max(0, min(1, v)) * 255) for v in best[1])
                hits[code].append((hx, name, pi))
out = {}
for code, hs in sorted(hits.items()):
    cnt = collections.Counter(h[0] for h in hs)
    hx, n = cnt.most_common(1)[0]
    out[code] = {"hex": hx, "n": n, "total": len(hs), "alts": [k for k in cnt if k != hx][:3], "src": sorted({f"{h[1]}:p{h[2]}" for h in hs})[:4]}
print("JSONSTART")
print(json.dumps(out, separators=(",", ":")))
print("JSONEND")
print("codigos:", len(out), collections.Counter(c[:2] for c in out))
