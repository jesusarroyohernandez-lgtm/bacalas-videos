#!/usr/bin/env python3
"""retention.py - lee la exportación de retención de YouTube Studio y encuentra las fugas.

    python3 retention.py retencion.csv --duration 600
    python3 retention.py retencion.csv --duration 600 --transcript transcripcion.srt
    python3 retention.py retencion.csv --json

Dos columnas: posición (porcentaje o segundos) y porcentaje que sigue viendo. Acepta decimales con
coma (45,2 %) y columnas separadas por coma, punto y coma o tabulador.

Separa tres problemas, porque tienen tres arreglos distintos:
  FUGA INICIAL  lo que pierdes en los primeros 30 segundos
  PRECIPICIOS   caídas bruscas: un momento concreto en el que se van
  GOTEO         la pérdida constante del tramo central

Con --transcript dice qué estabas diciendo en cada precipicio. Si la posición va en porcentaje hace
falta también --duration (segundos) para saberlo.
"""
import csv, json, os, re, sys

def number(c):
    """'45,2 %', '45.2', '1.234,5' y '1,234.5' -> float; None si no es un número"""
    c = re.sub(r"[%\s]", "", c)
    if "," in c and "." in c:
        c = c.replace(".", "").replace(",", ".") if c.rfind(",") > c.rfind(".") else c.replace(",", "")
    else:
        c = c.replace(",", ".")
    try: return float(c)
    except ValueError: return None

def load_csv(path):
    rows = []
    raw = open(path, newline="", encoding="utf-8-sig", errors="replace").read()
    delim = ";" if ";" in raw else "\t" if "\t" in raw else ","
    for r in csv.reader(raw.splitlines(), delimiter=delim):
        vals = [n for n in map(number, r) if n is not None]
        if len(vals) >= 2: rows.append((vals[0], vals[1]))
    return rows

def main():
    a = sys.argv[1:]
    as_json = "--json" in a; a = [x for x in a if x != "--json"]
    tr = a[a.index("--transcript") + 1] if "--transcript" in a else None
    files = [x for x in a if not x.startswith("--") and x != tr]
    if not files or not os.path.exists(files[0]): print(__doc__); sys.exit(1)
    rows = load_csv(files[0])
    if len(rows) < 8: print("no he podido leer al menos 8 puntos en ese csv"); sys.exit(1)
    xs = [r[0] for r in rows]; ys = [r[1] for r in rows]
    pct_axis = max(xs) <= 100.5
    dur = None
    if "--duration" in a: dur = float(a[a.index("--duration") + 1])
    def at(x): return (x / 100.0 * dur) if (pct_axis and dur) else x
    start = ys[0] or 100.0
    # HOOK: the first 30 seconds, or the first 10% when the axis is a percentage and we have no duration
    cutoff = 30.0 if not pct_axis else (30.0 / dur * 100 if dur else 10.0)
    hook_end = min((y for x, y in rows if x <= cutoff), default=start)
    hook_leak = start - hook_end
    drops = []
    for i in range(1, len(rows)):
        d = ys[i - 1] - ys[i]
        span = xs[i] - xs[i - 1] or 1
        drops.append((d / span, xs[i - 1], xs[i], d))
    drops.sort(reverse=True)
    cliffs = [{"from": round(a1, 2), "to": round(b1, 2), "lost": round(d, 2),
               "at_seconds": round(at(a1), 1) if (not pct_axis or dur) else None}
              for _, a1, b1, d in drops[:5] if d > 0.8]
    mid = [d for d, x0, _, _ in [(r[0], r[1], r[2], r[3]) for r in drops] if x0 > cutoff]
    slide = sum(mid) / len(mid) if mid else 0
    said = {}
    if tr and os.path.exists(tr):
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "yt-edit"))
        from deadair import load as load_cues
        cues = load_cues(tr)
        for c in cliffs:
            if c["at_seconds"] is None: continue
            t = c["at_seconds"]
            near = [q[2] for q in cues if q[0] <= t + 4 and q[1] >= t - 4]
            said[str(c["from"])] = " ".join(near)[:140]
    out = {"points": len(rows), "start": start, "hook_leak": round(hook_leak, 2),
           "end": ys[-1], "cliffs": cliffs, "slide_per_unit": round(slide, 3), "said": said}
    if as_json: print(json.dumps(out, indent=1, ensure_ascii=False)); return
    print(f"\n  {files[0]}   {len(rows)} puntos   {ys[0]:.1f}% -> {ys[-1]:.1f}%\n")
    verdict = "sana" if hook_leak < 25 else "pierde" if hook_leak < 40 else "grave"
    print(f"  FUGA INICIAL  {hook_leak:.1f}% perdido en el arranque   [{verdict}]")
    print(f"              por debajo de 25 es sano. Arregla la primera frase antes que nada.\n")
    print("  PRECIPICIOS   los momentos en que se fueron")
    for c in cliffs:
        where = f"{c['at_seconds']:.0f}s" if c["at_seconds"] is not None else f"{c['from']}"
        print(f"    -{c['lost']:5.1f}%  en {where:>8}" + (f"   \"{said.get(str(c['from']),'')}\"" if said else ""))
    if not cliffs: print("    ninguno supera el 0,8% - se pierde gente poco a poco, no de golpe")
    print(f"\n  GOTEO         {slide:.3f}% por unidad en el tramo central")
    print( "              un goteo constante es ritmo, no contenido. Corta el centro, no lo reescribas.\n")

if __name__ == "__main__":
    main()
