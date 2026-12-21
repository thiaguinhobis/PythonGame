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


# Consertos do Brython 3.14.3 (só valem lá; no CPython nada muda):
# - re.fullmatch acha o texto, mas perde os grupos: vira re.match com \Z no fim.
# - deque(maxlen=...) dá TypeError: troca por uma deque simples, em Python puro.
# - Sem conserto: "".split() e "  ".split() devolvem [''] (no CPython: []). Evite no conteúdo.
class _Deque:
    def __init__(self, iterable=(), maxlen=None):
        self.maxlen = maxlen
        self._itens = []
        self.extend(iterable)

    def _cortar(self, do_comeco):
        while self.maxlen is not None and len(self._itens) > self.maxlen:
            self._itens.pop(0 if do_comeco else -1)

    def append(self, x):
        self._itens.append(x)
        self._cortar(True)

    def appendleft(self, x):
        self._itens.insert(0, x)
        self._cortar(False)

    def extend(self, iterable):
        for x in iterable:
            self.append(x)

    def extendleft(self, iterable):
        for x in iterable:
            self.appendleft(x)

    def pop(self):
        if not self._itens:
            raise IndexError("pop from an empty deque")
        return self._itens.pop()

    def popleft(self):
        if not self._itens:
            raise IndexError("pop from an empty deque")
        return self._itens.pop(0)

    def clear(self):
        self._itens.clear()

    def rotate(self, n=1):
        if self._itens:
            n %= len(self._itens)
            self._itens[:] = self._itens[-n:] + self._itens[:-n]

    def count(self, x):
        return self._itens.count(x)

    def index(self, x):
        return self._itens.index(x)

    def remove(self, x):
        self._itens.remove(x)

    def reverse(self):
        self._itens.reverse()

    def __len__(self):
        return len(self._itens)

    def __iter__(self):
        return iter(self._itens)

    def __reversed__(self):
        return reversed(self._itens)

    def __getitem__(self, i):
        return self._itens[i]

    def __setitem__(self, i, x):
        self._itens[i] = x

    def __contains__(self, x):
        return x in self._itens

    def __eq__(self, outro):
        return isinstance(outro, _Deque) and self._itens == outro._itens

    def __repr__(self):
        if self.maxlen is None:
            return f"deque({self._itens!r})"
        return f"deque({self._itens!r}, maxlen={self.maxlen})"


def _sqlite3_do_navegador():
    """O Brython não tem sqlite3. Este módulo imita o pedaço que o app ensina,
    usando o SQLite de verdade compilado para JavaScript (sql.js, que o worker
    carrega antes de rodar um código que usa sqlite3)."""
    import types
    from browser import self as _w

    mod = types.ModuleType("sqlite3")

    class Error(Exception):
        pass

    class DatabaseError(Error):
        pass

    class OperationalError(DatabaseError):
        pass

    class IntegrityError(DatabaseError):
        pass

    class ProgrammingError(DatabaseError):
        pass

    for _classe in (Error, DatabaseError, OperationalError, IntegrityError, ProgrammingError):
        _classe.__module__ = "sqlite3"
        _classe.__qualname__ = _classe.__name__

    def _erro(e):
        msg = str(e)
        if "Error: " in msg:
            msg = msg.split("Error: ", 1)[1]
        msg = msg.strip()
        if "constraint failed" in msg:
            return IntegrityError(msg)
        return OperationalError(msg)

    def _ler_sql(sql):
        """Conta os ? e os :nome fora de textos e diz se há mais de um comando."""
        posicionais, nomes, i, n, varios = 0, [], 0, len(sql), False
        while i < n:
            c = sql[i]
            if c in "'\"":
                fim = sql.find(c, i + 1)
                i = n if fim < 0 else fim + 1
                continue
            if sql.startswith("--", i):
                fim = sql.find("\n", i)
                i = n if fim < 0 else fim + 1
                continue
            if c == "?":
                posicionais += 1
            elif c == ":" and i + 1 < n and (sql[i + 1].isalpha() or sql[i + 1] == "_"):
                j = i + 1
                while j < n and (sql[j].isalnum() or sql[j] == "_"):
                    j += 1
                nomes.append(sql[i + 1:j])
                i = j
                continue
            elif c == ";" and sql[i + 1:].strip():
                varios = True
            i += 1
        return posicionais, nomes, varios

    def _conferir_parametros(sql, params):
        posicionais, nomes, varios = _ler_sql(sql)
        if varios:
            raise ProgrammingError("You can only execute one statement at a time.")
        if isinstance(params, dict):
            if posicionais:
                raise ProgrammingError("Binding 1 has no name, but you supplied a dictionary (which has only names).")
            for nome in nomes:
                if nome not in params:
                    raise ProgrammingError(f"You did not supply a value for binding parameter :{nome}.")
            return {k: params[k] for k in nomes}
        if not isinstance(params, (tuple, list, str)):
            raise ProgrammingError("parameters are of unsupported type")
        params = list(params)
        usados = posicionais + len(nomes)
        if len(params) != usados:
            raise ProgrammingError(f"Incorrect number of bindings supplied. The current statement uses {usados}, and there are {len(params)} supplied.")
        return params

    def _js(params):
        # via JSON, para virar um objeto JS puro (o float do Brython não passa direto)
        if isinstance(params, dict):
            return _w.JSON.parse(json.dumps({":" + k: _valor_js(v) for k, v in params.items()}))
        return _w.JSON.parse(json.dumps([_valor_js(v) for v in params]))

    def _valor_js(v):
        if isinstance(v, bool):
            return int(v)
        if v is None or isinstance(v, (int, float, str)):
            return v
        raise ProgrammingError(f"Error binding parameter: type '{type(v).__name__}' is not supported")

    def _ponteiro(stmt):
        # o endereço do comando no SQLite: a maior propriedade numérica do objeto
        nums = [getattr(stmt, k) for k in _w.Object.keys(stmt)]
        nums = [n for n in nums if isinstance(n, int)]
        return max(nums) if nums else 0

    def _linha(stmt, n):
        # via JSON para virar Python puro; a coluna REAL (tipo 2) volta como float,
        # senão 20.0 viraria 20 (o JavaScript não separa um do outro)
        valores = json.loads(_w.JSON.stringify(stmt.get()))
        p = _ponteiro(stmt)
        if p and hasattr(_w.SQL, "_sqlite3_column_type"):
            for i in range(n):
                if isinstance(valores[i], int) and _w.SQL._sqlite3_column_type(p, i) == 2:
                    valores[i] = float(valores[i])
        return tuple(valores)

    bancos = {}

    class Cursor:
        def __init__(self, con):
            self.connection = con
            self._linhas, self.description = [], None
            self.rowcount, self.lastrowid, self.arraysize = -1, None, 1

        def execute(self, sql, params=()):
            con = self.connection
            con._conferir()
            comando = sql.lstrip().split(None, 1)[0].upper() if sql.strip() else ""
            if comando in ("INSERT", "UPDATE", "DELETE", "REPLACE") and not con._em_transacao:
                con._db.run("BEGIN")
                con._em_transacao = True
            if comando in ("BEGIN",):
                con._em_transacao = True
            if comando in ("COMMIT", "END", "ROLLBACK"):
                con._em_transacao = False
            params = _conferir_parametros(sql, params)
            try:
                # (stmt.bind não serve: no Brython, .bind de um objeto JS vira addEventListener)
                stmt = con._db.prepare(sql, _js(params)) if params else con._db.prepare(sql)
            except Exception as e:
                raise _erro(e) from None
            linhas = []
            try:
                nomes = list(stmt.getColumnNames())
                while stmt.step():
                    linhas.append(_linha(stmt, len(nomes)))
            except Exception as e:
                stmt.free()
                raise _erro(e) from None
            stmt.free()
            self._linhas = linhas
            self.description = tuple((n, None, None, None, None, None, None) for n in nomes) if nomes else None
            if comando in ("INSERT", "UPDATE", "DELETE", "REPLACE"):
                self.rowcount = con._db.getRowsModified()
                if comando in ("INSERT", "REPLACE"):
                    self.lastrowid = con._db.exec("SELECT last_insert_rowid()")[0].values[0][0]
            else:
                self.rowcount = -1
            con.total_changes = con._db.exec("SELECT total_changes()")[0].values[0][0]
            return self

        def executemany(self, sql, seq):
            total = 0
            for params in seq:
                self.execute(sql, params)
                total += max(self.rowcount, 0)
            self.rowcount = total
            return self

        def executescript(self, script):
            con = self.connection
            con._conferir()
            if con._em_transacao:
                con._db.run("COMMIT")
                con._em_transacao = False
            try:
                con._db.exec(script)
            except Exception as e:
                raise _erro(e) from None
            return self

        def fetchone(self):
            return self._linhas.pop(0) if self._linhas else None

        def fetchall(self):
            linhas, self._linhas = self._linhas, []
            return linhas

        def fetchmany(self, size=None):
            n = self.arraysize if size is None else size
            linhas, self._linhas = self._linhas[:n], self._linhas[n:]
            return linhas

        def __iter__(self):
            return self

        def __next__(self):
            if not self._linhas:
                raise StopIteration
            return self._linhas.pop(0)

        def close(self):
            self._linhas = []

    class Connection:
        def __init__(self, nome):
            if nome == ":memory:" or nome not in bancos:
                db = _w.SQL.Database.new()
                if nome != ":memory:":
                    bancos[nome] = db
            else:
                db = bancos[nome]
            self._db, self._em_transacao, self._fechada = db, False, False
            self.total_changes = 0
            self.row_factory = None

        def _conferir(self):
            if self._fechada:
                raise ProgrammingError("Cannot operate on a closed database.")

        def cursor(self):
            self._conferir()
            return Cursor(self)

        def execute(self, sql, params=()):
            return Cursor(self).execute(sql, params)

        def executemany(self, sql, seq):
            return Cursor(self).executemany(sql, seq)

        def executescript(self, script):
            return Cursor(self).executescript(script)

        def commit(self):
            self._conferir()
            if self._em_transacao:
                self._db.run("COMMIT")
                self._em_transacao = False

        def rollback(self):
            self._conferir()
            if self._em_transacao:
                self._db.run("ROLLBACK")
                self._em_transacao = False

        def close(self):
            if not self._fechada:
                self.rollback()
                self._fechada = True

        def __enter__(self):
            return self

        def __exit__(self, tipo, valor, tb):
            if tipo is None:
                self.commit()
            else:
                self.rollback()
            return False

    def connect(nome, *args, **kwargs):
        return Connection(str(nome))

    for nome, obj in list(locals().items()):
        if not nome.startswith("_") and nome not in ("mod", "types", "bancos", "nome", "obj", "args", "kwargs"):
            setattr(mod, nome, obj)
    mod.sqlite_version = str(_w.SQL_VERSAO) if hasattr(_w, "SQL_VERSAO") else "3"
    mod.PARSE_DECLTYPES = 1
    return mod


def _consertar_brython(codigo):
    """Só importa re e collections quando o código usa, para o app abrir rápido."""
    if sys.implementation.name.lower() != "brython":
        return
    if "fullmatch" in codigo:
        import re
        if not getattr(re.fullmatch, "_consertado", False):
            original = re.fullmatch

            def _fullmatch(pattern, string, flags=0):
                if isinstance(pattern, str):
                    return re.match("(?:" + pattern + r")\Z", string, flags)
                return original(pattern, string, flags)

            _fullmatch._consertado = True
            re.fullmatch = _fullmatch
    if "sqlite3" in codigo:
        # um banco novo a cada execução, como um programa que acabou de abrir
        sys.modules["sqlite3"] = _sqlite3_do_navegador()
    if "deque" in codigo:
        import collections
        collections.deque = _Deque
    if "DictWriter" in codigo:
        # o writer do Brython não aceita a linha como gerador: vira lista.
        import csv
        if not getattr(csv.DictWriter._dict_to_list, "_consertado", False):
            original_csv = csv.DictWriter._dict_to_list

            def _dict_to_list(self, rowdict):
                return list(original_csv(self, rowdict))

            _dict_to_list._consertado = True
            csv.DictWriter._dict_to_list = _dict_to_list
    if "sort_keys" in codigo:
        # o json do Brython ignora sort_keys: ordenamos antes.
        import json as _json
        if not getattr(_json.dumps, "_consertado", False):
            dumps_original = _json.dumps

            def _ordenar(o):
                if isinstance(o, dict):
                    return {k: _ordenar(o[k]) for k in sorted(o)}
                if isinstance(o, (list, tuple)):
                    return [_ordenar(x) for x in o]
                return o

            def _dumps(obj, *args, sort_keys=False, **kwargs):
                return dumps_original(_ordenar(obj) if sort_keys else obj, *args, **kwargs)

            def _dump(obj, fp, *args, **kwargs):
                fp.write(_dumps(obj, *args, **kwargs))

            _dumps._consertado = True
            _json.dumps, _json.dump = _dumps, _dump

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
            texto = disco[nome] if newline is not None else disco[nome].replace("\r\n", "\n")
            return _Arquivo(disco, nome, modo, texto)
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

    _consertar_brython(codigo)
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
        if type(e).__module__ == "sqlite3":
            texto = f"sqlite3.{tipo}: {msg}"
        if tipo == "JavascriptError" and "XMLHttpRequest" in msg:
            # no Brython, importar um módulo que não existe vira um erro de rede
            tipo = "ModuleNotFoundError"
            msg = texto = "ModuleNotFoundError: esse módulo não existe (confira o nome no import)"
        erro = {"tipo": tipo, "msg": msg, "linha": linha, "texto": texto}
    finally:
        sys.stdout = antigo
    return json.dumps({"partes": partes, "erro": erro})
