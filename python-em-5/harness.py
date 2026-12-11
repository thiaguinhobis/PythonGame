# Roda o código do aluno e devolve a saída separada da entrada digitada.
# O mesmo arquivo roda no app (Brython) e no validar.py (CPython), para os
# dois conferirem do mesmo jeito.
#
# Arquivos: o navegador não tem disco, então open() usa arquivos de mentira
# guardados na memória. O exercício diz quais arquivos já existem.
import io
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


class _Arquivo:
    """Um arquivo de texto que vive na memória; ao fechar, grava no disco de mentira.
    (Não herda de io.StringIO porque, no Brython, a herança quebra.)"""

    def __init__(self, disco, nome, modo, texto):
        self._disco, self._nome, self._modo = disco, nome, modo
        self._texto, self._pos, self.closed = texto, 0, False
        self.name, self.mode = nome, modo
        if "a" in modo:
            self._pos = len(texto)

    def _aberto(self):
        if self.closed:
            raise ValueError("I/O operation on closed file.")

    def read(self, n=-1):
        self._aberto()
        fim = len(self._texto) if n is None or n < 0 else self._pos + n
        pedaco = self._texto[self._pos:fim]
        self._pos += len(pedaco)
        return pedaco

    def readline(self):
        self._aberto()
        i = self._texto.find("\n", self._pos)
        fim = len(self._texto) if i < 0 else i + 1
        linha = self._texto[self._pos:fim]
        self._pos = fim
        return linha

    def readlines(self):
        return list(self)

    def __iter__(self):
        return self

    def __next__(self):
        linha = self.readline()
        if not linha:
            raise StopIteration
        return linha

    def write(self, texto):
        self._aberto()
        if "r" in self._modo and "+" not in self._modo:
            raise io.UnsupportedOperation("not writable")
        texto = str(texto)
        self._texto = self._texto[:self._pos] + texto + self._texto[self._pos + len(texto):]
        self._pos += len(texto)
        return len(texto)

    def writelines(self, linhas):
        for linha in linhas:
            self.write(linha)

    def seek(self, pos, de=0):
        self._pos = pos if de == 0 else len(self._texto) + pos if de == 2 else self._pos + pos
        return self._pos

    def flush(self):
        pass

    def close(self):
        if not self.closed and ("w" in self._modo or "a" in self._modo):
            self._disco[self._nome] = self._texto
        self.closed = True

    def __enter__(self):
        return self

    def __exit__(self, *erro):
        self.close()
        return False


def _abridor(disco):
    def _open(nome, modo="r", encoding=None, newline=None):
        nome = str(nome)
        if "b" in modo:
            raise ValueError("aqui no app só há arquivos de texto (sem 'b' no modo)")
        if "r" in modo:
            if nome not in disco:
                raise FileNotFoundError(f"[Errno 2] No such file or directory: '{nome}'")
            return _Arquivo(disco, nome, modo, disco[nome])
        if "a" in modo:
            return _Arquivo(disco, nome, modo, disco.get(nome, ""))
        if "w" in modo or "x" in modo:
            return _Arquivo(disco, nome, "w", "")
        raise ValueError(f"invalid mode: '{modo}'")
    return _open


def _run(codigo, entradas, arquivos="{}"):
    partes = []
    fila = list(entradas)
    disco = dict(json.loads(arquivos) if isinstance(arquivos, str) else (arquivos or {}))

    def _input(pergunta=""):
        if not fila:
            raise EOFError("o programa pediu mais input() do que o exercício fornece")
        valor = fila.pop(0)
        partes.append(["i", str(pergunta) + valor + "\n"])
        return valor

    ambiente = {"__name__": "__main__", "input": _input, "open": _abridor(disco)}
    antigo = sys.stdout
    sys.stdout = _Saida(partes)
    erro = None
    try:
        # exec direto do texto: no Brython, compile() quebra funções com anotação de tipo
        exec(codigo, ambiente)
    except BaseException as e:  # o aluno pode errar de qualquer jeito
        linha = None
        for quadro in traceback.extract_tb(e.__traceback__):
            if quadro.filename in ("<string>", "<seu código>"):
                linha = quadro.lineno
        if linha is None:
            linha = getattr(e, "lineno", None)
        texto = "".join(traceback.format_exception_only(type(e), e)).strip()
        tipo, msg = type(e).__name__, str(e)
        if tipo == "JavascriptError" and "XMLHttpRequest" in msg:
            # no Brython, importar um módulo que não existe vira um erro de rede
            tipo = "ModuleNotFoundError"
            msg = texto = "ModuleNotFoundError: esse módulo não existe (confira o nome no import)"
        erro = {"tipo": tipo, "msg": msg, "linha": linha, "texto": texto}
    finally:
        sys.stdout = antigo
    return json.dumps({"partes": partes, "erro": erro})
