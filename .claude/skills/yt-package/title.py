#!/usr/bin/env python3
"""title.py - revisa título y miniatura de YouTube como pareja antes de publicar.

    python3 title.py --title "..." --thumb "LO HIZO SOLA"
    python3 title.py titulos.txt           # uno por línea, ordenados
    python3 title.py --title "..." --json

La unidad es la pareja, no el título. Un título que repite el texto de la miniatura desperdicia la
mitad de la superficie de clic, y es el error más común que esto detecta.

Longitud: YouTube corta hacia los 60 caracteres en la búsqueda de escritorio y hacia los 40 en el
inicio del móvil. Se avisa de los dos porque fallan distinto: en escritorio se pierde el final, en
el móvil se puede perder el tema.
"""
import json, re, sys, os

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "yt-script"))
from es import NUMBER, fold, nfc  # noqa: E402

DESKTOP, MOBILE, HARD = 60, 40, 100
VAGUE = re.compile(r"^(increibles?|brutal(es)?|locuras?|loc[oa]s?|enormes?|masiv[oa]s?|definitiv[oa]s?|mejor(es)?|"
                   r"potentes?|poderos[oa]s?|secret[oa]s?|revolucionari[oa]s?|alucinantes?|flipantes?|epic[oa]s?|"
                   r"impresionantes?|espectacular(es)?|tremend[oa]s?|bestial(es)?|perfect[oa]s?|complet[oa]s?)$")
STOP = set("""el la los las lo un una unos unas de del a al en y e o u con por para sin sobre que se es son era fue
mi mis tu tus su sus yo me te nos os le les este esta esto estos estas ese esa eso asi como cuando donde cual quien
muy mas ha he hay si no ya""".split())
MONTHS = re.compile(r"\b(enero|febrero|marzo|abril|mayo|junio|julio|agosto|sep?tiembre|octubre|noviembre|diciembre|"
                    r"lunes|martes|miercoles|jueves|viernes|sabado|domingo|nochevieja|navidad)\b")

def words(t): return re.findall(r"[^\W_]+", nfc(t).lower())

def stem(w):
    """fiesta/fiestas y canción/canciones cuentan como la misma palabra"""
    f = fold(w)
    return re.sub(r"(?<=[lnrdz])es$|s$", "", f) if len(f) > 4 else f

def content(t): return {stem(w): w for w in words(t) if fold(w) not in STOP}

def check(title, thumb=None):
    t = nfc(title.strip())
    n = len(t)
    issues, good = [], []
    if n > HARD: issues.append(("longitud", f"{n} caracteres - el límite de YouTube es {HARD}"))
    elif n > DESKTOP: issues.append(("longitud", f"{n} caracteres - la búsqueda de escritorio corta hacia {DESKTOP}"))
    else: good.append(f"{n} caracteres, dentro del corte de escritorio ({DESKTOP})")
    if n > MOBILE:
        head = t[:MOBILE].rsplit(" ", 1)[0]
        issues.append(("móvil", f'en el móvil se ve más o menos "{head}..." - comprueba que se entiende el tema'))
    caps = [w for w in re.findall(r"[^\W_]+", t) if len(w) > 2 and w.isupper()]
    if len(caps) > 2: issues.append(("gritos", f"{len(caps)} palabras en mayúsculas - más de dos parece spam"))
    elif caps: good.append(f"{len(caps)} {'palabra' if len(caps) == 1 else 'palabras'} en mayúsculas para dar énfasis")
    v = [w for w in words(t) if VAGUE.match(fold(w))]
    if v: issues.append(("vago", f"{', '.join(sorted(set(v)))} - cámbialo por una cifra, un nombre o una fecha"))
    nums = [m.group().strip() for p in (NUMBER, MONTHS) for m in p.finditer(fold(t))]
    toks = t.split()
    names = [] if t.isupper() else [x.strip("¿?¡!\"'«»“”(),.:;") for p, x in zip(toks, toks[1:])
             if x.lstrip("¿¡\"'«“(")[:1].isupper() and p[-1] not in ".?!…:|-" and not (len(x) > 2 and x.isupper())]
    if nums: good.append(f"lleva un dato concreto ({', '.join(nums[:3])})")
    elif names: good.append(f"lleva un nombre propio ({', '.join(names[:3])})")
    else: issues.append(("sin-dato", "ni cifra, ni fecha, ni nombre - es el arreglo más fiable"))
    if t.endswith("?"): good.append("pregunta abierta en el título")
    front = [w for w in words(t)[:3] if fold(w) not in STOP]
    if not front: issues.append(("arranque", "las tres primeras palabras son relleno - adelanta el tema"))
    if thumb:
        tw, hw = content(t), content(thumb)
        shared = [hw[k] for k in hw if k in tw]
        if shared:
            issues.append(("repetido", f"la miniatura repite el título en: {', '.join(sorted(shared))} - "
                                       "debe decir lo que el título no dice"))
        else:
            good.append("miniatura y título usan palabras distintas")
        if len(words(thumb)) > 4:
            issues.append(("miniatura", f"{len(words(thumb))} palabras en la miniatura - a tamaño real, tres es el tope"))
    score = max(0, min(100, 100 - 14 * len(issues) + 4 * len(good)))
    return {"title": t, "chars": n, "score": score, "issues": issues, "good": good}

def show(r):
    print(f'\n  "{r["title"]}"')
    print(f"  {r['chars']} caracteres   nota {r['score']}/100")
    for k, m in r["issues"]: print(f"    x  {k:<12} {m}")
    for m in r["good"]:      print(f"    ok              {m}")

def main():
    a = sys.argv[1:]
    as_json = "--json" in a; a = [x for x in a if x != "--json"]
    thumb = a[a.index("--thumb") + 1] if "--thumb" in a else None
    if "--title" in a:
        rows = [check(a[a.index("--title") + 1], thumb)]
    elif a and os.path.exists(a[0]):
        rows = [check(l, thumb) for l in open(a[0], encoding="utf-8-sig").read().splitlines() if l.strip()]
    else:
        print(__doc__); sys.exit(1)
    rows.sort(key=lambda r: -r["score"])
    if as_json: print(json.dumps(rows, indent=1, ensure_ascii=False)); return
    for r in rows: show(r)
    print()

if __name__ == "__main__":
    main()
