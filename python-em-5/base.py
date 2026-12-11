# Ferramentas para escrever o conteúdo (usadas pelo conteudo.py e pelos blocos/).


def C(s):
    """Tira a quebra de linha do começo e do fim de um bloco de código."""
    return s.strip("\n")


def P(codigo, opcoes, certa, explicacao, entradas=None, erro=None, confere=True, pergunta=None,
      conceito=None, arquivos=None):
    """Pergunta de múltipla escolha. Com confere=True, o validador roda o código e
    exige que a saída real bata com a opção certa (e só com ela)."""
    q = {"codigo": C(codigo) if codigo else "", "opcoes": opcoes, "certa": certa,
         "explicacao": explicacao, "confere": confere}
    if entradas:
        q["entradas"] = entradas
    if erro:
        q["erro"] = erro
    if pergunta:
        q["pergunta"] = pergunta
    if conceito:
        q["conceito"] = conceito
    if arquivos:
        q["arquivos"] = arquivos
    return q


def E(enunciado, casos, dicas, solucao, inicial="", deve=None, nao=None, arquivos=None):
    """Exercício: casos = [(entradas, saída esperada)], exatamente 2 dicas.
    arquivos = {"nome.csv": "conteúdo"} que já existem quando o código roda."""
    ex = {"enunciado": enunciado, "inicial": C(inicial) + ("\n" if inicial else ""),
          "casos": [{"entradas": c[0], "esperado": c[1]} for c in casos],
          "deve": deve or [], "nao": nao or [], "dicas": dicas, "solucao": C(solucao)}
    if arquivos:
        ex["arquivos"] = arquivos
    return ex


def M(id, bloco, nivel, titulo, resumo, requer, ex):
    """Mini-projeto: abre quando o degrau "requer" estiver feito."""
    return {"id": id, "bloco": bloco, "nivel": nivel, "titulo": titulo, "resumo": resumo, "requer": requer, **ex}
