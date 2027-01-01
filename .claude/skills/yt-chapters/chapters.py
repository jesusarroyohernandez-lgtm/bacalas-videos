#!/usr/bin/env python3
"""chapters.py - capítulos de YouTube a partir de una transcripción con tiempos.

    python3 chapters.py transcripcion.srt         # o .vtt / .json de whisper
    python3 chapters.py transcripcion.srt --target 8 --json

Imprime un bloque para pegar en la descripción. Comprueba las reglas de YouTube: empezar en 0:00, al
menos tres capítulos y 10 segundos como mínimo cada uno. Si se incumple alguna, YouTube no crea los
capítulos y no avisa.

Los límites salen de las pausas reales, según su duración y cuánto cambia el vocabulario. Es un
borrador para retitular, no un resumen.
"""
import json, os, re, sys
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "yt-edit"))
from deadair import load, parse_ts  # noqa: E402  (el mismo lector para las dos)

from es import fold, nfc  # noqa: E402  (deadair ya añade yt-script al path)

STOP = set("""para pero porque como cuando donde quien quienes cual cuales cuanto cuanta cuantos cuantas sobre entre
desde hasta hacia segun contra durante mediante ante bajo tras este esta esto estos estas estan ese esa eso esos esas
aquel aquella aquellos aquellas aqui ahi alli alla ellos ellas nosotros nosotras vosotros vosotras usted ustedes
nuestro nuestra nuestros nuestras vuestro vuestra suyo suya tuyo mismo misma mismos mismas otro otra otros otras todo
toda todos todas cada algo alguien algun alguna algunos algunas nada nadie ningun ninguna mucho mucha muchos muchas
poco poca pocos pocas tanto tanta tantos tantas tambien tampoco entonces luego despues antes ahora siempre nunca
mientras aunque solo solamente bueno buena pues vale claro venga digamos sabes plan tipo casi bastante demasiado
menos mejor peor bien asi aun todavia ademas incluso cosa cosas vez veces verdad gente ser estar haber tener hacer
decir poder querer saber venir deber siendo sido estado estaba estaban estamos estais eres somos sois eran fue fueron
fuera sera seran seria sean haya hayan habia habian habra habido hemos habeis tengo tiene tienes tienen tenemos tenia
tenian hago hace haces hacen hacemos hizo hecho haciendo digo dice dices dicen dijo dicho puedo puede puedes pueden
podemos podia quiero quiere quieres quieren queria vamos vais voy iban ibamos viene vienen creo parece dos tres
video videos""".split())

def tokens(text):
    return [w for w in re.findall(r"[^\W\d_]{4,}", nfc(text).lower()) if fold(w) not in STOP]

def keywords(text): return {fold(w) for w in tokens(text)}

def mmss(t):
    t = int(t); h, m, s = t // 3600, (t % 3600) // 60, t % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"

def main():
    a = sys.argv[1:]
    as_json = "--json" in a; a = [x for x in a if x != "--json"]
    target = int(a[a.index("--target") + 1]) if "--target" in a else 7
    a = [x for x in a if not x.startswith("--") and not x.isdigit()]
    if not a or not os.path.exists(a[0]): print(__doc__); sys.exit(1)
    cues = load(a[0])
    if len(cues) < 6: print("muy pocos subtítulos para sacar capítulos"); sys.exit(1)
    dur = cues[-1][1]
    cand = []
    for i in range(1, len(cues)):
        gap = cues[i][0] - cues[i - 1][1]
        before = " ".join(c[2] for c in cues[max(0, i - 12):i])
        after = " ".join(c[2] for c in cues[i:i + 12])
        kb, ka = keywords(before), keywords(after)
        shift = 1 - (len(kb & ka) / len(kb | ka)) if (kb | ka) else 0
        cand.append((gap * 1.6 + shift * 3.2, cues[i][0], i))
    cand.sort(reverse=True)
    picked, MIN = [0.0], 10.0
    for _, t, i in cand:
        if len(picked) >= target: break
        if all(abs(t - p) >= MIN for p in picked) and dur - t >= MIN:
            picked.append(t)
    picked.sort()
    chapters = []
    for n, t in enumerate(picked):
        end = picked[n + 1] if n + 1 < len(picked) else dur
        text = " ".join(c[2] for c in cues if c[0] >= t and c[1] <= end)
        kw = [w for w, _ in Counter(tokens(text)).most_common(3)]  # a igualdad, por orden de aparición
        title = " ".join(kw).capitalize() or "Sección"
        chapters.append({"start": round(t, 2), "label": mmss(t), "draft_title": title,
                         "seconds": round(end - t, 2)})
    ok = len(chapters) >= 3 and chapters[0]["start"] == 0 and all(c["seconds"] >= MIN for c in chapters)
    if as_json:
        print(json.dumps({"valid": ok, "chapters": chapters}, indent=1, ensure_ascii=False)); return
    print()
    for c in chapters: print(f"  {c['label']} {c['draft_title']}")
    print(f"\n  {len(chapters)} capítulos"
          f"{'' if ok else '  -- NO VÁLIDO: YouTube exige 3 o más, empezar en 0:00 y 10 s como mínimo cada uno'}")
    print("  Retitula cada línea antes de pegar. Son las palabras del tema, no las tuyas.\n")

if __name__ == "__main__":
    main()
