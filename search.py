import re, unicodedata
MAP = str.maketrans({"ي":"ی","ى":"ی","ك":"ک","ہ":"ہ","ه":"ہ","ة":"ہ","أ":"ا","إ":"ا"})

def normalize(s):
    s = unicodedata.normalize("NFKD", str(s or "")).translate(MAP)
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return " ".join(re.sub(r"[^\w\s-]", " ", s).split())

def search(query, products):
    """Exact SKU/barcode/name first, then partial, then fuzzy alias."""
    from difflib import SequenceMatcher
    q = normalize(query)
    if not q:
        return list(products)
    out = []
    for p in products:
        exact = [normalize(p.get(k)) for k in ("sku","barcode","name","name_ur")]
        alias = [normalize(a) for a in (p.get("aliases") or "").split("|")]
        if q in exact: score = 3
        elif any(q in x for x in exact if x): score = 2
        elif q in alias: score = 1.5
        else:
            score = max((SequenceMatcher(None, q, w).ratio() for a in alias+exact for w in [a, *a.split()] if w), default=0)
            if score < .75: continue
        out.append((score, p))
    return [p for _, p in sorted(out, key=lambda x: -x[0])]
