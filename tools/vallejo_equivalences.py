"""Equivalencias de las cartas de color de Vallejo (tablas de los PDF oficiales).

Uso (en CI, con los PDF en /tmp/vpdf): python3 tools/vallejo_equivalences.py > equivalencias.json
Cada registro junta los códigos de Vallejo que la tabla da como equivalentes (Game Color, Game Air vieja y nueva,
Hobby Paint, Model Color, Mecha, imprimaciones) y los de otras marcas (Citadel por nombre, Mr. Color por código).
"""
import json
import re
import sys

import fitz

VCODE = re.compile(r"^(?:28|69|7[0-7])\.\d{3}$")

# (archivo, página, {texto de cabecera: papel})
TABLES = [
    ("CC266-Game_Color-NewIC.pdf", 0),
    ("CC298-Game_Air.pdf", 1),
    ("CC064-MechaColor-Rev03-baja.pdf", 0),
    ("CC063-Hobby_Paint-Rev02-baja.pdf", 1),
]


def role(header):
    h = re.sub(r"\s+", " ", header or "").strip().lower()
    if "citadel" in h:
        return "citadel"
    if "mr." in h and "color" in h:
        return "mrcolor"
    if h.startswith("ref") or h.endswith("ref.") or h in ("ref.", "model color", "game color", "game air") and False:
        return "code"
    if re.match(r"^(ref\.?|ga ref\.|gc ref\.|hobby paint ref\.|primers ref\.|mecha ref\.|vallejo ref\.)", h) or "ref." in h:
        return "code"
    if h in ("model color", "game color", "game air") and "descrip" not in h:
        return "code_or_name"
    return "name"


def lines(cell):
    return [x.strip() for x in (cell or "").split("\n") if x.strip()]


def parse(path, page):
    d = fitz.open(path)
    out = []
    for t in d[page].find_tables(strategy="lines").tables:
        rows = t.extract()
        if not rows:
            continue
        # Cabecera: la fila donde aparecen "Ref"/"Citadel"/"REF."; en la carta de Game Color va pegada a la primera fila de datos
        hi = next((i for i, r in enumerate(rows[:3]) if any(c and re.search(r"\bref\b|citadel|mr\.", c, re.I) for c in r)), None)
        if hi is None:
            continue
        head = rows[hi]
        roles = []
        for c in head:
            ls = lines(c)
            text = " ".join(x for x in ls if not VCODE.match(x) and not re.match(r"^[A-Z][a-z]", x) or re.search(r"ref|citadel|mr\.|color|air|descrip|name", x, re.I))
            roles.append(role(text) if ls else "")
        # La cabecera de Game Color trae además el primer dato: se separa
        data = rows[hi:] if any(VCODE.match(x) for c in head for x in lines(c)) else rows[hi + 1:]
        # Grupos: cada vez que se repite la columna de código inicial empieza otro registro de la misma fila
        for r in data:
            group = []
            groups = [group]
            for ci, c in enumerate(r):
                rl = roles[ci] if ci < len(roles) else ""
                if not rl:
                    if group:
                        group = []
                        groups.append(group)
                    continue
                if rl in ("code", "code_or_name") and group and group[0][0] == rl and len([g for g in group if g[0] == rl]) and ci > 0 and roles[ci - 1] in ("name", "citadel", "mrcolor") and group[-1][0] in ("name", "citadel", "mrcolor") and any(g[0] == "citadel" or g[0] == "mrcolor" for g in group):
                    group = []
                    groups.append(group)
                ls = [x for x in lines(c) if x != "-"]
                if ci < len(head) and r is head:
                    ls = [x for x in ls if not re.search(r"^(ref\.?|gc|ga|hp|citadel|game color|game air|hobby paint|mr\.|color|mecha|name|vallejo)$", x, re.I)]
                group.append((rl, ls))
            for g in groups:
                codes_cols = [ls for rl, ls in g if rl in ("code", "code_or_name") and all(VCODE.match(x) for x in ls) and ls]
                if not codes_cols:
                    continue
                n = max(len(c) for c in codes_cols)
                cit = [ls for rl, ls in g if rl == "citadel"]
                mr = [ls for rl, ls in g if rl == "mrcolor"]
                for i in range(n):
                    codes = [c[i] for c in codes_cols if len(c) == n or (n == 1 and c)]
                    codes = sorted(set(codes))
                    rec = {"codes": codes}
                    if cit and len(cit[0]) == n:
                        rec["citadel"] = [cit[0][i]]
                    if mr and len(mr[0]) == n and re.match(r"^(C|H|UG|GX)\d+$", mr[0][i]):
                        rec["mrcolor"] = [mr[0][i]]
                    if len(codes) > 1 or rec.get("citadel") or rec.get("mrcolor"):
                        out.append(rec)
    return out


def main():
    allr = []
    for f, p in TABLES:
        recs = parse("/tmp/vpdf/" + f, p)
        print(f"{f}: {len(recs)} equivalencias", file=sys.stderr)
        for r in recs:
            r["src"] = f.split("-")[0]
        allr += recs
    print(json.dumps(allr, ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
