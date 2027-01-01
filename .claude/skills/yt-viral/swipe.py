#!/usr/bin/env python3
"""swipe.py - ordena vídeos según cuánto superó cada uno a SU canal y nombra la fórmula.

    python3 swipe.py recogidos.json
    python3 swipe.py recogidos.json --min 2.0 --json

La entrada es una lista que recoges tú, un objeto por vídeo:

    [{"channel":"Un canal","title":"...","views":412000,"url":"...","duration":613}, ...]

Las visitas a secas miden el tamaño del canal, no la idea. Por eso cada vídeo se puntúa como
MÚLTIPLO DE LA MEDIANA DE SU CANAL. Hacen falta al menos cuatro vídeos por canal; si no, se avisa.

La fórmula sale de yt-script/hooks.json y se compara con el TÍTULO, en español y, si no encaja, en
inglés. Es un juicio sobre las palabras, no una explicación de por qué funcionó.
"""
import json, os, re, statistics, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "yt-script"))
from es import classify  # noqa: E402

def main():
    a = sys.argv[1:]
    as_json = "--json" in a; a = [x for x in a if x != "--json"]
    lo = float(a[a.index("--min") + 1]) if "--min" in a else 1.5
    files = [x for x in a if not x.startswith("--") and not re.match(r"^[\d.]+$", x)]
    if not files or not os.path.exists(files[0]): print(__doc__); sys.exit(1)
    rows = json.load(open(files[0], encoding="utf-8-sig"))
    if isinstance(rows, dict): rows = rows.get("videos", [])
    by = {}
    for r in rows: by.setdefault(r.get("channel", "?"), []).append(r)
    out, thin = [], []
    for ch, vids in by.items():
        views = [float(v.get("views", 0) or 0) for v in vids]
        med = statistics.median(views) if views else 0
        if len(vids) < 4:
            thin.append((ch, len(vids)))
            continue
        for v in vids:
            m = (float(v.get("views", 0) or 0) / med) if med else 0
            out.append({"channel": ch, "title": v.get("title", ""), "views": int(v.get("views", 0) or 0),
                        "median": int(med), "multiple": round(m, 2),
                        "formula": classify(v.get("title", ""))[0], "url": v.get("url", "")})
    out = [r for r in out if r["multiple"] >= lo]
    out.sort(key=lambda r: -r["multiple"])
    if as_json: print(json.dumps({"outliers": out, "skipped_thin_channels": thin}, indent=1, ensure_ascii=False)); return
    print(f"\n  {len(rows)} vídeos de {len(by)} canales, destacados a partir de {lo}x\n")
    for r in out[:25]:
        print(f"    {r['multiple']:5.2f}x  {r['views']:>9,}  mediana {r['median']:>9,}   {r['channel'][:22]:<22} {r['title'][:52]}")
        print(f"            {r['formula']}")
    if not out: print("    ninguno supera el umbral - recoge más por canal o baja --min")
    if thin:
        print(f"\n  descarto {len(thin)} canal(es) con menos de 4 vídeos - una mediana de uno o")
        print( "  dos vídeos no es una mediana: " + ", ".join(f"{c} ({n})" for c, n in thin[:6]))
    counts = {}
    for r in out: counts[r["formula"]] = counts.get(r["formula"], 0) + 1
    if counts:
        print("\n  fórmulas entre los destacados")
        for f, n in sorted(counts.items(), key=lambda x: -x[1]):
            print(f"    {n:2d}x  {f}")
    print()

if __name__ == "__main__":
    main()
