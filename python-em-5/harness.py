# Roda o código do aluno e devolve a saída separada da entrada digitada.
# O mesmo arquivo roda no app (Pyodide) e no validar.py, para os dois
# conferirem do mesmo jeito.
import json
import sys
import traceback


class _Saida:
    def __init__(self, partes):
        self.partes = partes

    def write(self, texto):
        if texto:
            self.partes.append(["o", texto])
        return len(texto)

    def flush(self):
        pass


def _run(codigo, entradas):
    partes = []
    fila = list(entradas)

    def _input(pergunta=""):
        if not fila:
            raise EOFError("o programa pediu mais input() do que o exercício fornece")
        valor = fila.pop(0)
        partes.append(["i", str(pergunta) + valor + "\n"])
        return valor

    ambiente = {"__name__": "__main__", "input": _input}
    antigo = sys.stdout
    sys.stdout = _Saida(partes)
    erro = None
    try:
        exec(compile(codigo, "<seu código>", "exec"), ambiente)
    except BaseException as e:  # o aluno pode errar de qualquer jeito
        linha = None
        for quadro in traceback.extract_tb(e.__traceback__):
            if quadro.filename == "<seu código>":
                linha = quadro.lineno
        if linha is None:
            linha = getattr(e, "lineno", None)
        texto = "".join(traceback.format_exception_only(type(e), e)).strip()
        erro = {"tipo": type(e).__name__, "msg": str(e), "linha": linha, "texto": texto}
    finally:
        sys.stdout = antigo
    return json.dumps({"partes": partes, "erro": erro})
