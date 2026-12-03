"""asyncio de brinquedo (Mundo 10, selo AutoRota).

No navegador, o asyncio de verdade não roda dentro do programa do jogador (o WebAssembly não
consegue pausar a pilha). Este módulo imita a parte da API que o jogo ensina, com um relógio
VIRTUAL: asyncio.run, asyncio.sleep, asyncio.gather, asyncio.create_task e
asyncio.get_running_loop().time(). As corrotinas se revezam como no asyncio real e terminam na
ordem dos tempos de espera, mas ninguém espera de verdade: 3 portais de 1 s acabam em 1 s virtual.
No PC (Mundo 8), o mesmo código roda com o asyncio de verdade.
"""
import contextlib
import heapq
import sys
from collections import deque

__all__ = ["run", "sleep", "gather", "create_task", "get_running_loop"]
_current = None


class _Sleep:
    def __init__(self, delay, result):
        self.delay = max(0.0, float(delay))
        self.result = result

    def __await__(self):
        return (yield ("sleep", self.delay, self.result))


def sleep(delay, result=None):
    """Pausa esta corrotina por `delay` segundos (virtuais) e deixa as outras rodarem."""
    return _Sleep(delay, result)


class Task:
    def __init__(self, coro):
        self.coro = coro
        self.done = False
        self.result_value = None
        self.exc = None
        self.waiters = []

    def result(self):
        if self.exc:
            raise self.exc
        return self.result_value

    def __await__(self):
        if not self.done:
            yield ("wait", self)
        return self.result()

    def __repr__(self):
        return f"<Task {'done' if self.done else 'pending'}>"


class _Gather:
    def __init__(self, aws, return_exceptions):
        self.aws = aws
        self.return_exceptions = return_exceptions

    def __await__(self):
        tasks = [_loop().ensure(a) for a in self.aws]
        results = []
        for t in tasks:
            if not t.done:
                yield ("wait", t)
            if t.exc and not self.return_exceptions:
                raise t.exc
            results.append(t.exc if t.exc else t.result_value)
        return results


def gather(*aws, return_exceptions=False):
    """Roda várias corrotinas ao mesmo tempo e devolve a lista dos resultados, na ordem pedida."""
    return _Gather(aws, return_exceptions)


def _wrap(aw):
    return (yield from aw.__await__())


class _Loop:
    def __init__(self):
        self.now = 0.0
        self.ready = deque()
        self.timers = []
        self.seq = 0

    def time(self):
        return self.now

    def ensure(self, aw):
        if isinstance(aw, Task):
            return aw
        if not hasattr(aw, "send") and hasattr(aw, "__await__"):
            aw = _wrap(aw)  # asyncio.sleep(...) direto no gather também vale, como no asyncio real
        if not hasattr(aw, "send"):
            raise TypeError(f"esperava uma corrotina (chame a função async com parênteses), veio {type(aw).__name__}")
        task = Task(aw)
        self.ready.append((task, None))
        return task

    def _finish(self, task):
        task.done = True
        for w in task.waiters:
            self.ready.append((w, None))
        task.waiters = []

    def _step(self, task, value):
        try:
            req = task.coro.send(value)
        except StopIteration as e:
            task.result_value = e.value
            self._finish(task)
            return
        except Exception as e:  # noqa: BLE001 - o erro fica guardado na tarefa (como no asyncio real)
            task.exc = e
            self._finish(task)
            return
        if not isinstance(req, tuple):
            raise RuntimeError("await de algo que não é do asyncio do jogo (use asyncio.sleep, gather ou tarefas)")
        if req[0] == "sleep":
            self.seq += 1
            heapq.heappush(self.timers, (self.now + req[1], self.seq, task, req[2]))
        elif req[0] == "wait":
            target = req[1]
            if target.done:
                self.ready.append((task, None))
            else:
                target.waiters.append(task)

    def run(self, coro):
        main = self.ensure(coro)
        while not main.done:
            if self.ready:
                task, value = self.ready.popleft()
                self._step(task, value)
            elif self.timers:
                when, _, task, value = heapq.heappop(self.timers)
                self.now = max(self.now, when)
                self._step(task, value)
            else:
                raise RuntimeError("todas as corrotinas estão esperando umas pelas outras (deadlock)")
        return main.result()


def _loop():
    if _current is None:
        raise RuntimeError("no running event loop (use asyncio.run(main()))")
    return _current


def get_running_loop():
    return _loop()


def create_task(coro):
    """Agenda a corrotina para rodar junto com as outras e devolve a tarefa (dá para dar await nela depois)."""
    return _loop().ensure(coro)


def run(coro):
    """Ponto de entrada: roda a corrotina principal até o fim e devolve o resultado."""
    global _current
    if _current is not None:
        raise RuntimeError("asyncio.run() cannot be called from a running event loop")
    _current = _Loop()
    try:
        return _current.run(coro)
    finally:
        _current = None


@contextlib.contextmanager
def installed():
    """Enquanto o código do jogador roda, `import asyncio` entrega este módulo."""
    me = sys.modules[__name__]
    old = sys.modules.get("asyncio")
    sys.modules["asyncio"] = me
    try:
        yield
    finally:
        if old is not None:
            sys.modules["asyncio"] = old
        else:
            sys.modules.pop("asyncio", None)
