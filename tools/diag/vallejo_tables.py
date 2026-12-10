import glob, json
import fitz
PAGES = {"CC266-Game_Color-NewIC.pdf": [0], "CC298-Game_Air.pdf": [1], "CC064-MechaColor-Rev03-baja.pdf": [0],
         "CC063-Hobby_Paint-Rev02-baja.pdf": [1], "CC340-R00-Model-Air-2026.pdf": [0, 1], "CC329-R00-Model-Color-NewIC.pdf": [0, 1],
         "CC095-Model_Wash-Rev17-baja.pdf": [1], "CC069-Metal_Color-Rev04-baja.pdf": [0, 1]}
for f, pages in PAGES.items():
    d = fitz.open("/tmp/vpdf/" + f)
    for p in pages:
        for strat in ["lines", "text"]:
            try:
                tabs = d[p].find_tables(strategy=strat)
            except Exception as e:
                print("ERR", f, p, e); continue
            for ti, t in enumerate(tabs.tables):
                rows = t.extract()
                if len(rows) < 3:
                    continue
                print(f"TAB {f} p{p} {strat} t{ti} bbox={[round(x) for x in t.bbox]} rows={len(rows)} cols={len(rows[0])}")
                for r in rows[:4]:
                    print("   ", json.dumps(r, ensure_ascii=False)[:300])
