"""es.py - lo que comparten las herramientas para trabajar en español.

Los patrones se escriben SIN tildes y se buscan en el texto sin tildes, porque los subtítulos
automáticos las pierden a menudo. Cuando la tilde cambia el significado (qué/que, cómo/como), el
patrón la lleva y entonces solo casa con el texto original.
"""
import json, os, re, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
FORMULAS = json.load(open(os.path.join(HERE, "hooks.json"), encoding="utf-8"))["hooks"]

def nfc(t): return unicodedata.normalize("NFC", t)

def fold(t):
    """minúsculas y sin tildes (ñ -> n)"""
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c))

def words(t): return re.findall(r"[a-z0-9]+(?:[.,][0-9]+)*%?", fold(t))

# "uno/una" quedan fuera: casi siempre son artículo, no cifra.
_N = (r"(?:dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce|trece|catorce|quince|"
      r"dieci[a-z]+|veinte|veinti[a-z]+|treinta|cuarenta|cincuenta|sesenta|setenta|ochenta|noventa|"
      r"cien|ciento|[a-z]*cient[oa]s|quinient[oa]s|mil|millon|millones)")
# Se aplica sobre fold(t). "treinta y dos mil" cuenta como una sola cifra.
NUMBER = re.compile(rf"\d+(?:[.,]\d+)*(?:\s?%)?|\b{_N}(?:\s(?:y\s)?{_N})*\b")

def classify(t):
    """(nombre, patrones que casan). Primero español; si no casa nada, los patrones en inglés."""
    raw = nfc(t).strip().lower()
    for key in ("match", "match_en"):
        best, hits = None, 0
        for f in FORMULAS:
            n = sum(1 for p in f[key] if re.search(p, fold(raw), re.I)
                    or (not p.isascii() and re.search(p, raw, re.I)))
            if n > hits: best, hits = f, n
        if best: return best["name"], hits
    return "Sin clasificar", 0
