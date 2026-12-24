import re
from typing import Dict, List

ALIASES = {
    "aloo": "potato",
    "alu": "potato",
    "آلو": "potato",
    "pyaz": "onion",
    "pyaaz": "onion",
    "پیاز": "onion",
    "daal": "lentils",
    "dal": "lentils",
    "دال": "lentils",
    "chawal": "rice",
    "چاول": "rice",
    "atta": "flour",
    "ata": "flour",
    "آٹا": "flour",
    "cheeni": "sugar",
    "chini": "sugar",
    "چینی": "sugar",
    "doodh": "milk",
    "دودھ": "milk",
    "oil": "cooking oil",
    "tel": "cooking oil",
    "تیل": "cooking oil",
}


def normalize_text(text: str) -> str:
    t = text.strip().lower()
    t = re.sub(r"[^\w\s\u0600-\u06FF]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def search_products(query: str, products: List[Dict]) -> List[Dict]:
    q = normalize_text(query)
    if not q:
        return products

    q_tokens = set(q.split())
    expanded_tokens = set(q_tokens)
    for tok in q_tokens:
        if tok in ALIASES:
            expanded_tokens.add(ALIASES[tok])

    scored = []
    for p in products:
        sku = normalize_text(p.get("sku", ""))
        name = normalize_text(p.get("name", ""))
        alias_str = normalize_text(p.get("aliases", ""))
        category = normalize_text(p.get("category", ""))

        score = 0
        if q == sku:
            score += 100
        elif q == name:
            score += 90
        elif q in name:
            score += 60
        elif q in sku:
            score += 50

        haystack = f"{name} {alias_str} {category}"
        for tok in expanded_tokens:
            if tok in haystack:
                score += 20

        if score > 0:
            scored.append((score, p))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [item[1] for item in scored]
