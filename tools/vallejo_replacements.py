"""Arma app/src/main/assets/vallejo_equivalences.json a partir de las equivalencias extraídas de las cartas
(tools/vallejo_equivalences.py) y de los códigos con muestra en las cartas 2026 (vigentes).

Uso: python3 tools/vallejo_replacements.py equivalencias.json codigos_vigentes.json
Para cada pintura de Vallejo del catálogo que está descontinuada o que no aparece en las cartas 2026, busca un
reemplazo vigente: primero en las tablas de equivalencias, luego por el mismo nombre y si no, por el color más
parecido del mismo tipo.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CATALOG = os.path.join(ROOT, "app", "src", "main", "assets", "catalog.json")
OUT = os.path.join(ROOT, "app", "src", "main", "assets", "vallejo_equivalences.json")
COVERED = {"Game Color", "Model Color", "Model Air", "Game Air", "Xpress Color", "Xpress Color Intense",
           "Game Color Wash", "Game Color Special FX", "Surface Primer", "Metal Color"}


def lab(h):
    h = h.lstrip("#")
    r, g, b = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    f = lambda u: ((u + 0.055) / 1.055) ** 2.4 if u > 0.04045 else u / 12.92
    r, g, b = f(r), f(g), f(b)
    x = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883
    ff = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    return 116 * ff(y) - 16, 500 * (ff(x) - ff(y)), 200 * (ff(y) - ff(z))


def de(a, b):
    return math.dist(lab(a), lab(b))


def norm(s):
    s = re.sub(r"\(.*?\)", "", s.lower())
    return re.sub(r"[^a-z0-9]", "", s)


def family(line):
    """Familia de líneas entre las que tiene sentido reemplazar: fantasía (Game/Xpress), modelismo (Model/Mecha), etc."""
    l = line.lower()
    if "primer" in l:
        return "primer"
    if "wash" in l:
        return "wash"
    if l.startswith(("game", "xpress")):
        return "game"
    if l.startswith(("model", "mecha", "panzer")):
        return "model"
    return l


def main():
    eq = json.load(open(sys.argv[1]))
    current = set(json.load(open(sys.argv[2])))
    cat = [r for r in json.load(open(CATALOG)) if r[0] == "Vallejo" and r[3]]
    # Vigentes: con muestra en las cartas 2026, o códigos de Game Air nueva (76.) y Hobby Paint (28.) de las tablas
    for rec in eq:
        for c in rec["codes"]:
            if c.startswith(("76.", "28.", "69.")):
                current.add(c)
    by_code = {r[3]: r for r in cat}
    cur_rows = [r for r in cat if r[3] in current and "descontinuada" not in r[1] and r[4]]
    repl = {}
    for r in cat:
        disc = "descontinuada" in r[1]
        if not disc and not (r[1] in COVERED and r[3] not in current):
            continue
        status = "desc" if disc else "nocarta"
        to, by = None, None
        # 1) Tablas de equivalencias
        cands = sorted({c for rec in eq if r[3] in rec["codes"] for c in rec["codes"] if c != r[3] and c in current and c in by_code})
        if cands:
            # La de la misma familia primero (Game Air vieja -> Game Air nueva 76.)
            air = "air" in r[1].lower()
            cands.sort(key=lambda c: (0 if (air and c.startswith("76.")) or (not air and c.startswith(r[3][:3])) else 1, c))
            to, by = cands[0], "tabla"
        # 1b) Game Air de fórmula vieja (72.7NN): la Game Air nueva 76.0NN o la Game Color 72.0NN
        m = re.match(r"^72\.7(\d\d)$", r[3])
        if not to and m:
            for c in ("76.0" + m.group(1), "72.0" + m.group(1)):
                if c in current and c in by_code:
                    to, by = c, "número"
                    break
        # 2) Mismo nombre en una línea vigente del mismo tipo
        if not to:
            same = [x for x in cur_rows if norm(x[2]) == norm(r[2]) and x[3] != r[3]]
            same.sort(key=lambda x: (x[5] != r[5], x[3]))
            if same:
                to, by = same[0][3], "nombre"
        # 3) El color más parecido del mismo tipo
        if not to and r[4]:
            fam = family(r[1])
            pool = [x for x in cur_rows if x[5] == r[5] and x[3] != r[3] and family(x[1]) == fam]
            if pool:
                best = min(pool, key=lambda x: de(r[4], x[4]))
                if de(r[4], best[4]) < 10:
                    to, by = best[3], "color"
        repl[r[3]] = {"status": status, **({"to": to, "by": by} if to else {})}
    data = {"eq": eq, "repl": repl}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    n_to = sum(1 for v in repl.values() if "to" in v)
    print(f"{len(eq)} equivalencias; {len(repl)} pinturas sin vigencia, {n_to} con reemplazo "
          f"({sum(1 for v in repl.values() if v.get('by') == 'tabla')} por tabla, "
          f"{sum(1 for v in repl.values() if v.get('by') == 'número')} por número, "
          f"{sum(1 for v in repl.values() if v.get('by') == 'nombre')} por nombre, "
          f"{sum(1 for v in repl.values() if v.get('by') == 'color')} por color)")


if __name__ == "__main__":
    main()
