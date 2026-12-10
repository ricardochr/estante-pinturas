"""Colores de las muestras de las cartas de Vallejo.

Para cada código (72.001…) busca la caja de la muestra justo encima (rectángulo vectorial o imagen), renderiza
la página y toma la mediana del centro de la caja: así sale el color que se ve, aunque la muestra sea una
imagen con degradado o tenga un rectángulo blanco detrás. Lee también el nombre que va debajo del código.
"""
import collections, glob, json, re, statistics
import fitz
CODE = re.compile(r"^\(?(7\d\.\d{3})[\).,:;]*$")
DPI = 100
S = DPI / 72

hits = collections.defaultdict(list)
names = collections.defaultdict(collections.Counter)
for f in sorted(glob.glob("/tmp/vpdf/*.pdf")):
    d = fitz.open(f)
    fname = f.split("/")[-1]
    for pi, pg in enumerate(d):
        words = pg.get_text("words")
        codes = [w for w in words if CODE.match(w[4])]
        if not codes:
            continue
        boxes = []
        for dr in pg.get_drawings():
            r = dr["rect"]
            if dr.get("fill") is not None and 12 <= r.width <= 90 and 10 <= r.height <= 70:
                boxes.append(fitz.Rect(r))
        for info in pg.get_image_info():
            r = fitz.Rect(info["bbox"])
            if 12 <= r.width <= 90 and 10 <= r.height <= 70:
                boxes.append(r)
        boxes_big = [fitz.Rect(i["bbox"]) for i in pg.get_image_info() if fitz.Rect(i["bbox"]).width > 90]
        boxes_big += [fitz.Rect(dr["rect"]) for dr in pg.get_drawings() if dr.get("fill") is not None and dr["rect"].width > 90 and dr["rect"].height > 70 and dr.get("fill") not in ((1, 1, 1), (1.0, 1.0, 1.0))]
        if not boxes and not boxes_big:
            continue
        pix = pg.get_pixmap(dpi=DPI)
        for w in codes:
            code = CODE.match(w[4]).group(1)
            best = None
            for r in boxes:
                gap = w[1] - r.y1
                if -4 <= gap <= 8 and abs(w[0] - r.x0) <= 7 and r.x1 > w[0] + 5:
                    score = abs(gap) + abs(w[0] - r.x0)
                    if best is None or score < best[0]:
                        best = (score, r)
            if not best:
                # Muestras que son parte de una imagen grande: la caja se estima justo encima del código
                big = [im for im in boxes_big if im.contains(fitz.Point(w[0] + 6, w[1] - 8))]
                if not big:
                    continue
                r = fitz.Rect(w[0], w[1] - 22, w[0] + 26, w[1] - 3)
                kind = "img"
            else:
                r = best[1]
                kind = "box"
            # Centro de la caja (40 % del ancho y del alto)
            x0, x1 = r.x0 + r.width * 0.3, r.x1 - r.width * 0.3
            y0, y1 = r.y0 + r.height * 0.3, r.y1 - r.height * 0.3
            px = []
            for yy in range(int(y0 * S), max(int(y0 * S) + 1, int(y1 * S))):
                for xx in range(int(x0 * S), max(int(x0 * S) + 1, int(x1 * S))):
                    if 0 <= xx < pix.width and 0 <= yy < pix.height:
                        px.append(pix.pixel(xx, yy)[:3])
            if not px:
                continue
            rgb = tuple(int(statistics.median(c[i] for c in px)) for i in range(3))
            hits[code].append(("#%02X%02X%02X" % rgb, fname, pi, kind))
            # Nombre: palabras de la línea siguiente, dentro del ancho de la caja
            line_y = w[3]
            nm = [x for x in words if line_y - 1 <= x[1] <= line_y + 9 and r.x0 - 3 <= x[0] < r.x1 + 2 and not CODE.match(x[4])]
            nm.sort(key=lambda x: x[0])
            if nm:
                names[code][" ".join(x[4] for x in nm)] += 1
def med(hs):
    return "#%02X%02X%02X" % tuple(int(statistics.median(int(h[0][1 + 2 * i:3 + 2 * i], 16) for h in hs)) for i in range(3))

out = {}
for code, hs in sorted(hits.items()):
    bysrc = collections.defaultdict(list)
    for h in hs:
        bysrc[h[1]].append(h)
    per = {src: {"hex": med(l), "n": len(l), "kind": sorted({x[3] for x in l})} for src, l in bysrc.items()}
    labs = collections.Counter(h[0] for h in hs)
    # Mediana por canal entre todas las apariciones (más estable que la moda con degradados)
    rgb = tuple(int(statistics.median(int(h[0][1 + 2 * i:3 + 2 * i], 16) for h in hs)) for i in range(3))
    out[code] = {"hex": "#%02X%02X%02X" % rgb, "total": len(hs), "vals": list(labs)[:5], "per": per,
                 "src": sorted({f"{h[1]}:p{h[2]}" for h in hs})[:4],
                 "name": names[code].most_common(1)[0][0] if names[code] else ""}
print("JSONSTART")
print(json.dumps(out, separators=(",", ":"), ensure_ascii=False))
print("JSONEND")
print("codigos:", len(out), collections.Counter(c[:2] for c in out))
