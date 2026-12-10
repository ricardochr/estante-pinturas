import glob, re
import fitz
KW = re.compile(r"descatalog|descontinu|discontinu|sustitu|replace|reemplaz|equivalen|antigua|old ref|nueva ref|new ref|substitut", re.I)
for f in sorted(glob.glob("/tmp/vpdf/*.pdf")):
    d = fitz.open(f)
    for i, pg in enumerate(d):
        t = pg.get_text()
        for m in KW.finditer(t):
            s = t[max(0, m.start() - 150): m.end() + 250].replace("\n", " | ")
            print(f"KW {f.split('/')[-1]} p{i}: {s}")
# Tablas con dos códigos en la misma fila (equivalencias): muestra filas del Game Color y Model Color
for f, p in [("/tmp/vpdf/CC266-Game_Color-NewIC.pdf", 0), ("/tmp/vpdf/CC329-R00-Model-Color-NewIC.pdf", 0), ("/tmp/vpdf/CC329-R00-Model-Color-NewIC.pdf", 1), ("/tmp/vpdf/CC340-R00-Model-Air-2026.pdf", 0)]:
    d = fitz.open(f)
    words = d[p].get_text("words")
    rows = {}
    for w in words:
        rows.setdefault((round(w[1] / 3), int(w[0] // 400)), []).append(w)
    n = 0
    for k in sorted(rows, key=lambda k: (k[1], k[0])):
        ws = sorted(rows[k], key=lambda w: w[0])
        line = " ".join(w[4] for w in ws)
        if len(re.findall(r"\b7\d\.\d{3}\b", line)) >= 2 and n < 60:
            print(f"ROW {f.split('/')[-1]} p{p} x{k[1]*400}: {line[:200]}")
            n += 1
