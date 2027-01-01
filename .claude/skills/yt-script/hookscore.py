#!/usr/bin/env python3
"""hookscore.py - puntúa un gancho de YouTube en español antes de gastar una toma en él.

Cinco propiedades de 0 a 100 y un veredicto que es 60% la media y 40% la más débil. Ese peso es
deliberado: un gancho con cuatro propiedades fuertes y una muerta pierde gente por la muerta, y la
media lo esconde.

    python3 hookscore.py ganchos.txt          # un gancho por línea, ordenados
    python3 hookscore.py --hook "una frase"   # puntuar uno solo
    python3 hookscore.py --json ganchos.txt   # salida para máquinas

QUÉ PUEDE DECIRTE Y QUÉ NO. Los pesos son los de la versión original en inglés, calibrada con 74
ganchos reales en inglés. Esta versión adapta el vocabulario y la gramática, pero NO está calibrada
con vídeos en español. Ni la original distinguía los éxitos de un creador de sus propios fracasos.
Una nota baja es motivo para releerlo; una nota alta nunca es una promesa.
"""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from es import NUMBER, classify, fold, nfc, words  # noqa: E402

FILLER = set("basicamente literalmente realmente simplemente solamente solo muy super pues bueno asi hola "
             "buenas chicos chicas gente familia bienvenidos bienvenidas hoy video canal suscribete "
             "suscribiros suscribanse".split())
VAGUE = re.compile(r"^(increibles?|brutal(es)?|locuras?|loc[oa]s?|enormes?|masiv[oa]s?|secret[oa]s?|potentes?|"
                   r"poderos[oa]s?|definitiv[oa]s?|mejor(es)?|revolucionari[oa]s?|alucinantes?|flipantes?|"
                   r"impresionantes?|espectacular(es)?|tremend[oa]s?|bestial(es)?|epic[oa]s?|asombros[oa]s?)$")

# --- segunda persona. El español omite el "tú" casi siempre, así que hay que mirar el verbo. ---
PRONOUN = re.compile(r"^(tu|tus|te|ti|contigo|tuy[oa]s?|vosotr[oa]s|os|vuestr[oa]s?|usted|ustedes)$")
VERB2 = set("""eres sois estas estais tienes teneis haces haceis vas vais has habeis puedes podeis quieres quereis
sabes sabeis dices ves veis vienes sales sigues crees piensas necesitas buscas usas pierdes ganas pagas gastas
malgastas desperdicias subes publicas grabas editas escribes miras escuchas bailas recuerdas acuerdas conoces
empiezas acabas terminas dejas llevas pasas llegas entras vives trabajas cometes fallas fracasas abres compras
pones quedas llamas sientes entiendes duermes bebes comes juegas debes fuiste eras ibas
hagas hagais vayas vayais subas publiques empieces compres uses pongas salgas entres pierdas dejes gastes tengas
puedas quieras sepas seas creas veas cometas pagues grabes edites
mira mirad imagina imaginate imaginaos escucha escuchad olvida olvidate deja dejad recuerda fijate
prueba espera aprende haz ven""".split())
# Sobre el texto CON tildes: terminaciones que solo son de segunda persona.
ENDING2 = re.compile(r"(?:[aei]rás|[aei]réis|áis|éis|[aei]rías|abas|[^x]iste|aste|asteis|isteis)$")
NOT2 = set("triste chiste insiste resiste consiste asiste persiste desiste embiste contraste desgaste traste "
           "paste baste subaste pilas abas seis".split())
# Formas que también son sustantivos ("las ganas", "tres compras", "la prueba"): tras determinante no cuentan.
DET = set("el la los las un una unos unas mis sus tus tu mi su estas estos esas esos esta de con muchas muchos varias "
          "dos tres cuatro cinco seis siete ocho nueve diez cada otra otras".split())
NOUNISH = set("ganas compras prueba pasas cuentas miras usas entradas llamas espera estas dejas comes creas entres "
              "cometas pagas subes mira eras uses".split())

STAKE = re.compile(r"\b(pierd\w+|perd(er|iste|isteis|emos|ido|ida|i|io)\b|malgast\w+|desperdici\w+|dej(a|as|e|es|o|ad|ar|aste) de|"
                   r"abandon\w+|fracas\w+|fall(o|os|a|as|an|ar|aste)\b|ruina|arruin\w+|cuesta|cuestan|costo|coste|"
                   r"riesgo|arriesg\w+|antes|para de|parad|nunca|jamas|mori\w*|muer\w+|mur(io|ieron)|se acab\w+)")
CURIOSITY = re.compile(r"\b(por que|hasta|antes|pero|nadie|casi|excepto|salvo|aunque|sin embargo|razon|motivo|"
                       r"en realidad)\b")
ASK = re.compile(r"\b(cómo|qué|cuál(es)?|cuándo|cuánt[oa]s?|dónde|quién(es)?)\b|¿\s*(como|que|cual|cuando|cuant[oa]s?|"
                 r"donde|quien)\b", re.I)
CLOSED = re.compile(r"\b(porque|asi que|para que|por eso|lo que significa|es decir)\b")

def specificity(t):
    w = words(t)
    if not w: return 0
    nums = len(NUMBER.findall(fold(t)))
    vague = sum(1 for x in w if VAGUE.match(x))
    filler = sum(1 for x in w if x in FILLER)
    s = 34 + nums * 22 - vague * 16 - filler * 5
    # mayúscula que no abre frase = algo con nombre propio
    toks = nfc(t).split()
    names = sum(1 for p, x in zip(toks, toks[1:])
                if x.lstrip("¿¡\"'«“(")[:1].isupper() and p[-1] not in ".?!…:")
    return max(0, min(100, s + min(18, 6 * names)))

def second_person(t):
    """posiciones de las palabras que hablan al espectador"""
    raw = re.findall(r"[^\W_]+", nfc(t).lower())
    hits = []
    for i, r in enumerate(raw):
        f = fold(r)
        if PRONOUN.match(f): hits.append(i); continue
        prev = fold(raw[i - 1]) if i else ""
        if f in VERB2:
            # "estás" con tilde es siempre verbo; "estas" sin tilde solo ante gerundio/participio
            if f == "estas" and r == "estas":
                if i + 1 < len(raw) and re.search(r"(ndo|ad[oa]|id[oa])$", fold(raw[i + 1])): hits.append(i)
                continue
            if f in NOUNISH and prev in DET: continue
            hits.append(i)
        # "salías" solo es claramente "tú" tras si/cuando/donde. Así "días" o "guías" no cuentan
        elif r.endswith("ías") and prev in ("si", "cuando", "donde"): hits.append(i)
        elif ENDING2.search(r) and f not in NOT2 and prev not in DET: hits.append(i)
    return hits

def address(t):
    hits = second_person(t)
    # "te pierdes", "tú tienes": pronombre y verbo pegados son UNA sola apelación, como "you lose"
    n = sum(1 for k, i in enumerate(hits) if k == 0 or i - hits[k - 1] > 1)
    first = 30 if hits and hits[0] < 6 else 0
    return max(0, min(100, 26 + n * 20 + first))

def stakes(t):
    f = fold(t)
    n = sum(1 for _ in STAKE.finditer(f))
    return max(0, min(100, 22 + n * 26 + (14 if NUMBER.search(f) else 0)))

def curiosity(t):
    f = fold(t)
    n = sum(1 for _ in CURIOSITY.finditer(f)) + sum(1 for _ in ASK.finditer(re.sub(r"por qué", "", nfc(t), flags=re.I)))
    q = 18 if re.search(r"\?[\"'»”)]*$", t.strip()) else 0
    # un gancho que se resuelve solo ya no deja hueco
    closed = -18 if CLOSED.search(f) else 0
    return max(0, min(100, 24 + n * 17 + q + closed))

def brevity(t):
    n = len(words(t))
    if n == 0: return 0
    # 9-24 palabras es lo que cabe hablado en unos 10 segundos
    if 9 <= n <= 24: return 100
    if n < 9:  return max(30, 100 - (9 - n) * 11)
    return max(10, 100 - (n - 24) * 7)

PROPS = [("CONCRECIÓN", specificity), ("APELACIÓN", address), ("EN JUEGO", stakes),
         ("CURIOSIDAD", curiosity), ("BREVEDAD", brevity)]

def score(t):
    parts = {n: fn(t) for n, fn in PROPS}
    vals = list(parts.values())
    verdict = round(0.6 * (sum(vals) / len(vals)) + 0.4 * min(vals))
    name, hits = classify(t)
    return parts, verdict, name, hits

def band(v): return "FUERTE" if v >= 72 else "ACEPTABLE" if v >= 55 else "FLOJO"

def report(t, parts, verdict, name, hits):
    print(f"\n  {t.strip()}")
    print(f"  {'-' * min(72, max(20, len(t.strip())))}")
    for k, v in parts.items():
        print(f"    {k:<12} {v:3d}  {'#' * (v // 5)}")
    print(f"    {'VEREDICTO':<12} {verdict:3d}  {band(verdict)}")
    print(f"    fórmula      {name}" + (f"  ({hits} {'patrones' if hits != 1 else 'patrón'})" if hits
          else "  (ninguna fórmula encaja: suele ser un resumen, no un gancho)"))
    low = min(parts, key=parts.get)
    print(f"    más débil    {low} - {FIX[low]}")

FIX = {
 "CONCRECIÓN": "cambia un adjetivo por una cifra, un nombre o una fecha",
 "APELACIÓN": "háblale de tú en las seis primeras palabras (vale el verbo: «pierdes», «tienes»)",
 "EN JUEGO": "di qué le cuesta seguir haciéndolo como ahora",
 "CURIOSIDAD": "corta la mitad de la frase que se responde a sí misma",
 "BREVEDAD": "entre 9 y 24 palabras. Léelo en voz alta y para donde te quedes sin aire",
}

def main():
    a = sys.argv[1:]
    as_json = "--json" in a
    a = [x for x in a if x != "--json"]
    if "--hook" in a:
        lines = [a[a.index("--hook") + 1]]
    elif a and os.path.exists(a[0]):
        lines = [l for l in open(a[0], encoding="utf-8-sig").read().splitlines() if l.strip()]
    else:
        print(__doc__); sys.exit(1 if not a else 0)
    out = []
    for t in lines:
        parts, verdict, name, hits = score(t)
        out.append({"hook": t.strip(), "properties": parts, "verdict": verdict,
                    "band": band(verdict), "formula": name, "matched": hits})
    out.sort(key=lambda r: -r["verdict"])
    if as_json:
        print(json.dumps([{k: v for k, v in r.items() if k != "matched"} for r in out], indent=1, ensure_ascii=False)); return
    for r in out:
        report(r["hook"], r["properties"], r["verdict"], r["formula"], r["matched"])
    if len(out) > 1:
        print(f"\n  ganador: {out[0]['hook'].strip()}  ({out[0]['verdict']}, {out[0]['band']})\n")

if __name__ == "__main__":
    main()
