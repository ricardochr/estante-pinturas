import base64, glob, re, sys
import fitz
CODE = re.compile(r"\b(7\d)\.(\d{3})\b")
for f in sorted(glob.glob("/tmp/vpdf/*.pdf")):
    d = fitz.open(f)
    print(f"### {f} pages={len(d)}")
    for i, pg in enumerate(d):
        words = pg.get_text("words")
        codes = [w for w in words if CODE.search(w[4])]
        dr = pg.get_drawings()
        fills = [x for x in dr if x.get("fill")]
        imgs = pg.get_images()
        print(f"  p{i} size={pg.rect.width:.0f}x{pg.rect.height:.0f} codes={len(codes)} fills={len(fills)} imgs={len(imgs)}")
        if codes[:3]:
            print("    ej:", [(w[4], round(w[0]), round(w[1])) for w in codes[:6]])
            # rectángulos rellenos cerca del primer código
            w = codes[0]
            near = [x for x in fills if abs(x["rect"].x0 - w[0]) < 80 and abs(x["rect"].y0 - w[1]) < 80]
            print("    fills cerca:", [(tuple(round(c, 3) for c in x["fill"]), [round(v) for v in x["rect"]]) for x in near[:6]])
for f, pages in [("/tmp/vpdf/CC266-Game_Color-NewIC.pdf", [0, 1, 2]), ("/tmp/vpdf/CC329-R00-Model-Color-NewIC.pdf", [0, 1])]:
    d = fitz.open(f)
    for p in pages:
        if p < len(d):
            pix = d[p].get_pixmap(dpi=60)
            print(f"IMG {f.split('/')[-1]} p{p} " + base64.b64encode(pix.tobytes("jpeg", jpg_quality=70)).decode())
