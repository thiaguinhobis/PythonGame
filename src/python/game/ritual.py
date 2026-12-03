"""Mapa 5Qs escrito como comentários no topo do código (a partir da W0-07).

    # ENTRADA: ...
    # FAZER: ...
    # RESTRIÇÕES: ...
    # RESULTADO: ...
    # PASSOS:
    # 1. ...

Cada grupo de palavras-chave de restrição encontrado revela um teste escondido.
"""
import re
import unicodedata

FIELDS = ["ENTRADA", "FAZER", "RESTRICOES", "RESULTADO", "PASSOS"]
LABELS = {"ENTRADA": "ENTRADA", "FAZER": "FAZER", "RESTRICOES": "RESTRIÇÕES", "RESULTADO": "RESULTADO", "PASSOS": "PASSOS"}


def fold(text):
    """minúsculas e sem acento: 'Restrições' -> 'restricoes'"""
    text = unicodedata.normalize("NFD", str(text))
    return "".join(c for c in text if unicodedata.category(c) != "Mn").lower()


def parse(code):
    """Devolve {campo: texto} juntando as linhas de comentário de cada campo."""
    found, current = {}, None
    for raw in code.splitlines():
        line = raw.strip()
        if not line.startswith("#"):
            continue
        body = line.lstrip("#").strip()
        m = re.match(r"([A-Za-zÇçÕõÃã]+)\s*:(.*)$", body)
        key = fold(m.group(1)).upper() if m else None
        if key in FIELDS:
            current = key
            found[current] = found.get(current, "") + " " + m.group(2).strip()
        elif current:
            found[current] = found[current] + " " + body
    return {k: v.strip() for k, v in found.items()}


def check(code, keyword_groups):
    fields = parse(code)
    missing = [LABELS[f] for f in FIELDS if len(fields.get(f, "")) < 2]
    restr = fold(fields.get("RESTRICOES", ""))
    revealed = [i for i, group in enumerate(keyword_groups or []) if any(fold(k) in restr for k in group)]
    return {"complete": not missing, "missing": missing, "revealed": revealed}
