#!/usr/bin/env python3
"""deadair.py - lista de cortes a partir de una transcripción con tiempos.

    python3 deadair.py transcripcion.srt         # o .vtt, o .json de whisper
    python3 deadair.py transcripcion.srt --floor 0.35 --json

Encuentra cuatro cosas y las imprime por orden de tiempo:
  SILENCIO   huecos entre frases más largos que el umbral
  REVISAR    huecos de más de 3 s: casi siempre música o escena sin diálogo. Se listan, no se suman
  MULETILLA  subtítulos que son solo relleno ("eh", "o sea", "bueno, pues")
  REPETIDO   una frase empezada dos veces

LO QUE NO HACE. No corta el archivo. Imprime la lista, lo que quitaría y la duración final, y tú lo
aplicas en tu editor. Aquí no se toca ningún vídeo.
"""
import json, os, re, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "yt-script"))
from es import fold  # noqa: E402

# Se aplica sobre fold(t). "sí", "no" y "claro" quedan fuera: solos suelen ser una respuesta, no
# relleno. "este" solo cuenta si va seguido de coma o puntos suspensivos ("este...").
SEP = r"[\s,.;:¿?¡!…-]"
FILLER_ONLY = re.compile(rf"^{SEP}*(?:(?:e+h*m*|a+h+|u+h+|u*m+|hm+|o+h+|bueno|pues|vale|ok|okay|o sea|a ver|en plan|tipo|"
                         rf"es que|digamos|basicamente|literalmente|en fin|y nada|pues nada|"
                         rf"sabes|me entiendes|como se dice|entonces|y|este+(?=\s*(?:,|\.\.|…)))(?:{SEP}+|$))+$")

# Nadie calla tanto en una toma hablada: un hueco así suele ser música o una escena sin diálogo.
LONG = 3.0

def is_filler(t):
    f = fold(t).strip()
    return bool(FILLER_ONLY.match(f)) and f.strip(" ,.") != "y"

def parse_ts(s):
    s = s.strip().replace(",", ".")
    p = s.split(":")
    return int(p[0]) * 3600 + int(p[1]) * 60 + float(p[2]) if len(p) == 3 else int(p[0]) * 60 + float(p[1])

def load(path):
    raw = open(path, encoding="utf-8", errors="replace").read()
    if path.endswith(".json"):
        d = json.loads(raw)
        segs = d.get("segments", d if isinstance(d, list) else [])
        return [(float(s["start"]), float(s["end"]), (s.get("text") or "").strip()) for s in segs]
    cues, cur = [], None
    for line in raw.splitlines():
        m = re.match(r"\s*(\d[\d:.,]+)\s*-->\s*(\d[\d:.,]+)", line)
        if m:
            cur = [parse_ts(m.group(1)), parse_ts(m.group(2)), []]
            cues.append(cur)
        elif cur is not None and line.strip() and not line.strip().isdigit():
            cur[2].append(line.strip())
    return [(a, b, " ".join(t)) for a, b, t in cues if t]

def norm(t): return re.findall(r"[a-z0-9]+", fold(t))

def main():
    a = sys.argv[1:]
    as_json = "--json" in a; a = [x for x in a if x != "--json"]
    floor = float(a[a.index("--floor") + 1]) if "--floor" in a else 0.45
    a = [x for x in a if not x.startswith("--") and not re.match(r"^[\d.]+$", x)]
    if not a or not os.path.exists(a[0]): print(__doc__); sys.exit(1)
    cues = load(a[0])
    if not cues: print("no hay subtítulos - ¿es un srt, vtt o json de whisper?"); sys.exit(1)
    dur = cues[-1][1]
    cuts = []
    for i, (s, e, t) in enumerate(cues):
        if is_filler(t):
            cuts.append({"kind": "MULETILLA", "start": s, "end": e, "why": t.strip()[:48]})
        if i:
            gap = s - cues[i - 1][1]
            if gap > floor:
                keep = floor / 2
                cuts.append({"kind": "SILENCIO" if gap <= LONG else "REVISAR", "start": round(cues[i - 1][1] + keep, 3),
                             "end": round(s - keep, 3), "why": f"{gap:.2f}s de hueco" + ("" if gap <= LONG else " - ¿música, baile o voz no transcrita? NO se cuenta como corte")})
        # A restart is compared against the last cue that was actually SPEECH. Comparing against
        # the literal previous cue misses every retake with an "um" between the two attempts, which
        # is most of them.
        if t.strip() and not is_filler(t):
            j = i - 1
            while j >= 0 and (is_filler(cues[j][2]) or not cues[j][2].strip()): j -= 1
            if j >= 0:
                a1, b1 = norm(cues[j][2])[:5], norm(t)[:5]
                if len(a1) >= 3 and a1 == b1:
                    cuts.append({"kind": "REPETIDO", "start": cues[j][0], "end": cues[j][1],
                                 "why": f'reinicio de "{" ".join(a1)}"'})
    cuts = [c for c in cuts if c["end"] > c["start"]]
    cuts.sort(key=lambda c: c["start"])
    removed = sum(c["end"] - c["start"] for c in cuts if c["kind"] != "REVISAR")
    review = sum(c["kind"] == "REVISAR" for c in cuts)
    if as_json:
        print(json.dumps({"source": a[0], "duration": dur, "cuts": cuts,
                          "removed": round(removed, 3), "out": round(dur - removed, 3)}, indent=1, ensure_ascii=False)); return
    print(f"\n  {a[0]}   {dur:.2f}s de entrada, {len(cues)} subtítulos, umbral de silencio {floor}s\n")
    for c in cuts:
        print(f"    {c['kind']:<9} {c['start']:8.2f} -> {c['end']:8.2f}   {c['end']-c['start']:5.2f}s   {c['why']}")
    print(f"\n  {len(cuts) - review} cortes, {removed:.2f}s fuera, quedan {dur - removed:.2f}s "
          f"({removed / dur * 100:.1f}% más corto)"
          + (f"\n  {review} {'hueco largo' if review == 1 else 'huecos largos'} por revisar mirando el vídeo" if review else "") + "\n")

if __name__ == "__main__":
    main()
