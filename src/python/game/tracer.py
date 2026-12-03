"""Rastreador de linhas: conta cada linha executada do código do jogador.

Serve para três coisas:
1. Saber qual linha está rodando (cada ação do mundo guarda a linha).
2. Gravar o histórico do passo a passo (linha + variáveis + saída até ali).
3. Parar loops infinitos: passou do limite de passos, vira "Carrossel Infinito".
"""
import reprlib
import sys
import types

PLAYER_FILE = "main.py"


class StepLimit(BaseException):
    """Loop infinito detectado. É BaseException para `except Exception` não engolir."""

    def __init__(self, steps, line):
        super().__init__(f"Program stopped after {steps} steps (line {line})")
        self.steps = steps
        self.line = line


_repr = reprlib.Repr()
_repr.maxstring = 60
_repr.maxother = 60
_repr.maxlist = 12
_repr.maxtuple = 12
_repr.maxdict = 8
_repr.maxset = 12
_repr.maxlevel = 3


def describe(value):
    """Devolve (tipo, texto) para mostrar no painel de variáveis."""
    if isinstance(value, types.FunctionType):
        return "function", f"função {value.__name__}()"
    if isinstance(value, type):
        return "class", f"classe {value.__name__}"
    try:
        text = _repr.repr(value)
    except Exception:  # repr quebrado de algum objeto do jogador
        text = "<?>"
    return type(value).__name__, text


def snapshot(names, hidden):
    """Foto rasa das variáveis: lista de [nome, tipo, valor]."""
    out = []
    for name, value in names.items():
        if name.startswith("__") or name in hidden or isinstance(value, types.ModuleType):
            continue
        t, text = describe(value)
        out.append([name, t, text])
    return out


class Tracer:
    def __init__(self, max_steps=200_000, record=False, max_history=1500,
                 hidden=(), out=None, world=None):
        self.max_steps = max_steps
        self.record = record
        self.max_history = max_history
        self.hidden = set(hidden)
        self.out = out          # buffer da saída (para gravar quanto já foi impresso)
        self.world = world      # mundo (para gravar quantas ações já aconteceram)
        self.steps = 0
        self.current_line = None
        self.history = []
        self.history_truncated = False
        self.lines_hit = set()

    # chamado pelo Python a cada nova função (frame) que começa
    def _global(self, frame, event, arg):
        if frame.f_code.co_filename != PLAYER_FILE:
            return None  # não rastreia o código interno do jogo
        return self._local

    # chamado a cada linha dentro do código do jogador
    def _local(self, frame, event, arg):
        if event == "line":
            self.steps += 1
            self.current_line = frame.f_lineno
            self.lines_hit.add(frame.f_lineno)
            if self.steps > self.max_steps:
                raise StepLimit(self.steps - 1, frame.f_lineno)
            if self.record:
                self._record(frame)
        return self._local

    def _record(self, frame, line=None):
        if len(self.history) >= self.max_history:
            self.history_truncated = True
            return
        entry = {
            "line": frame.f_lineno if line is None else line,
            "vars": self.frame_vars(frame),
            "out": self.out.tell() if self.out else 0,
            "act": len(self.world.actions) if self.world else 0,
        }
        self.history.append(entry)

    def frame_vars(self, frame):
        """Variáveis visíveis no momento: globais, e as locais se estiver numa função."""
        g = snapshot(frame.f_globals, self.hidden)
        if frame.f_code.co_name == "<module>":
            return {"global": g}
        return {"global": g, "local": snapshot(frame.f_locals, self.hidden),
                "function": frame.f_code.co_name}

    def start(self):
        sys.settrace(self._global)

    def stop(self):
        sys.settrace(None)
