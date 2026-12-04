"""Mundo Programável: a API do jogo sai de UM registro (content/api/registry.json).

Daqui saem, sem código especial por missão:
- os objetos que o jogador usa (o personagem com o nome dele, o `courier`, a nave `pardal`);
- os bloqueios ("ainda não liberado"): cada membro diz qual missão o ensina (`unlocked_by`);
- os atributos ao vivo (`thiago.uniform_color = "red"` vira uma ação "set" que a cena aplica na hora);
- o help() e o dir() em português.
O autocompletar e o Manual (lado JS) leem o mesmo registro.

Objetos com `enforce: false` (world, robot) não são embrulhados: continuam os objetos de sempre,
o registro só serve para o help() e o autocompletar.
"""
import difflib

from world import CourierError

REG = {"objects": [], "colors": []}
BY_ID = {}


def configure(registry):
    REG.clear()
    REG.update(registry)
    BY_ID.clear()
    for obj in REG.get("objects", []):
        BY_ID[obj["id"]] = obj


def _members(obj):
    return {m["name"]: m for m in obj["members"]}


def _fill(text, me):
    return text.replace("{me}", me)


class LockedError(CourierError, AttributeError):
    """Membro que existe, mas que o jogo ainda não ensinou."""


def _attr_error(en, pt):
    err = _ApiAttributeError(en, pt, kind="attribute", monster="🔧 Ferramenta Trocada")
    return err


class _ApiAttributeError(CourierError, AttributeError):
    pass


_ApiAttributeError.__name__ = "AttributeError"
_ApiAttributeError.__qualname__ = "AttributeError"


class Method:
    """Um método da API já ligado ao objeto. Chamar = chamar o método de verdade."""

    def __init__(self, fn, meta, label):
        self._fn = fn
        self._meta = meta
        self._label = label

    def __call__(self, *args, **kwargs):
        return self._fn(*args, **kwargs)

    def __repr__(self):
        return f"<método {self._label}.{self._meta['name']}>"


class Entity:
    """O objeto que o jogador manipula. Confere bloqueio, nome errado e valores dos atributos ao vivo."""

    def __init__(self, obj, label, target, state, world, unlocked):
        d = self.__dict__
        d["_obj"] = obj
        d["_label"] = label            # nome que aparece nas mensagens (ex.: thiago)
        d["_target"] = target          # objeto Python de verdade (Courier) ou None
        d["_state"] = state            # atributos ao vivo (dict)
        d["_world"] = world
        d["_unlocked"] = unlocked      # None = tudo liberado
        d["_members"] = _members(obj)

    # ---- bloqueios ----
    def _open(self, meta):
        u = self._unlocked
        return u is None or not self._obj.get("enforce", True) or meta.get("unlocked_by") in u

    def _locked(self, meta):
        mid = meta.get("unlocked_by", "?")
        what = f"{self._label}.{meta['name']}" + ("()" if meta["kind"] == "method" else "")
        return LockedError(
            f"'{meta['name']}' is not unlocked yet",
            f"🔒 {what} existe, mas ainda não foi liberado: você aprende na missão {mid}. "
            f"Por enquanto, use o que já aprendeu (veja com dir({self._label})).",
            kind="locked", monster="🔒 Cadeado do Correio")

    def _unknown(self, name):
        names = [n for n, m in self._members.items() if self._open(m)]
        close = difflib.get_close_matches(name, names, n=1, cutoff=0.6)
        hint = f" Você quis dizer {close[0]}?" if close else ""
        return _attr_error(
            f"'{self._obj['id']}' object has no attribute '{name}'",
            f"{self._label} não tem nada chamado {name!r}.{hint} "
            f"Para ver tudo o que ele tem, use print(dir({self._label})) ou help({self._label}).")

    # ---- leitura ----
    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        meta = self._members.get(name)
        if meta is None:
            raise self._unknown(name)
        if not self._open(meta):
            raise self._locked(meta)
        if meta["kind"] == "method":
            return Method(getattr(self._target, name), meta, self._label)
        if name in self._state:
            return self._state[name]
        return getattr(self._target, name)

    # ---- escrita (atributos ao vivo) ----
    def __setattr__(self, name, value):
        meta = self._members.get(name)
        if meta is None:
            raise self._unknown(name)
        if not self._open(meta):
            raise self._locked(meta)
        if meta["kind"] == "method":
            raise _attr_error(f"cannot assign to method '{name}'",
                              f"{name} é um método (uma ação): a gente chama, não troca. Use {self._label}.{name}(...).")
        if not meta.get("live"):
            ex = _fill(meta.get("doc_pt", ""), self._label)
            raise _attr_error(f"can't set attribute '{name}'",
                              f"{self._label}.{name} é só de leitura. {ex}")
        value = _check_value(self._label, meta, value)
        self._state[name] = value
        self._world._emit("set", obj=self._obj["id"], attr=name, value=value, look=meta.get("look"))

    def __dir__(self):
        return sorted(n for n, m in self._members.items() if self._open(m))

    def __repr__(self):
        if self._obj["id"] == "player":
            c = self._target
            return f"<Entregador {self._label} em {c._pos} olhando para {c._facing!r}>"
        extra = ", ".join(f"{k}={v!r}" for k, v in self._state.items())
        return f"<{self._obj['title_pt']}: {extra}>"


def _check_value(label, meta, value):
    t, name = meta.get("type"), meta["name"]
    where = f"{label}.{name}"
    if t == "color":
        ok = isinstance(value, str) and (value.strip().lower() in REG.get("colors", []) or
                                         (len(value.strip()) == 7 and value.strip().startswith("#")))
        if not ok:
            cores = ", ".join(f'"{c}"' for c in REG.get("colors", [])[:8])
            raise CourierError(f"invalid color for {name}: {value!r}",
                               f"{where} precisa de uma cor em inglês, entre aspas: {cores}... "
                               f"ou um código como \"#1abc9c\". Você mandou {value!r}.",
                               kind="value", monster="📦 Pacote-Mímico")
        return value.strip().lower()
    if t == "bool":
        if not isinstance(value, bool):
            raise CourierError(f"{name} expects True or False, got {value!r}",
                               f"{where} só aceita True ou False (sem aspas, com T e F maiúsculos). Você mandou {value!r}.",
                               kind="type", monster="📦 Pacote-Mímico")
        return value
    if t == "float":
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise CourierError(f"{name} expects a number, got {type(value).__name__}",
                               f"{where} é um número (sem aspas), como 1.8. Você mandou {value!r}.",
                               kind="type", monster="📦 Pacote-Mímico")
        lo, hi = meta.get("min"), meta.get("max")
        if (lo is not None and value < lo) or (hi is not None and value > hi):
            raise CourierError(f"{name} out of range: {value}",
                               f"{where} vai de {lo} a {hi}. Você mandou {value}.", kind="value")
        return float(value)
    if t == "str":
        if not isinstance(value, str):
            raise CourierError(f"{name} expects a str, got {type(value).__name__}",
                               f"{where} é um texto: escreva entre aspas. Você mandou {value!r}.",
                               kind="type", monster="📦 Pacote-Mímico")
        value = value.strip()
        if not value or len(value) > meta.get("max_len", 40):
            raise CourierError(f"{name} length invalid",
                               f"{where} precisa ter de 1 a {meta.get('max_len', 40)} letras.", kind="value")
        return value
    return value


class _LockedObject:
    """Objeto do registro que ainda não foi liberado: qualquer uso explica em que missão ele chega."""

    def __init__(self, obj):
        self.__dict__["_obj"] = obj

    def _err(self, *_):
        o = self.__dict__["_obj"]
        name = o["names"][0]
        raise LockedError(f"'{name}' is not unlocked yet",
                          f"🔒 {name} ({o['title_pt']}) existe, mas ainda não foi liberado: você conhece na missão {o.get('unlocked_by', '?')}.",
                          kind="locked", monster="🔒 Cadeado do Correio")

    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        self._err()

    __setattr__ = _err
    __repr__ = _err
    __str__ = _err

    def __dir__(self):
        return []


DEFAULT_STATE = {
    "player": {"uniform_color": "teal", "has_cap": True, "height": 1.75, "name": "Entregador"},
    "pardal": {"color": "white", "name": "Pardal"},
}


def build(ns, world, api, me, states, unlocked):
    """Põe os objetos do registro no namespace. Devolve (nomes escondidos, estados finais)."""
    unlocked = None if unlocked is None else set(unlocked)
    states = states or {}
    final = {}
    hidden = set()
    if not BY_ID:  # registro não carregado (testes antigos): só o courier de sempre
        if "courier" in api:
            ns["courier"] = world.courier
        return hidden, final
    label = me or "courier"
    if "courier" in api and "player" in BY_ID:
        st = dict(DEFAULT_STATE["player"], **(states.get("player") or {}))
        final["player"] = st
        ent = Entity(BY_ID["player"], label, world.courier, st, world, unlocked)
        ns["courier"] = ent
        hidden.add("courier")
        if me:
            ns[me] = ent
            hidden.add(me)
    pardal = BY_ID.get("pardal")
    if pardal and (unlocked is None or pardal.get("unlocked_by") in unlocked):
        st = dict(DEFAULT_STATE["pardal"], **(states.get("pardal") or {}))
        final["pardal"] = st
        ns["pardal"] = Entity(pardal, "pardal", None, st, world, unlocked)
        hidden.add("pardal")
    elif pardal:
        ns["pardal"] = _LockedObject(pardal)  # existe, mas qualquer uso explica quando libera
        hidden.add("pardal")
    ns["help"] = _make_help(ns, me, unlocked)
    hidden.add("help")
    return hidden, final


# ---------------- help() em português ----------------
def _registry_for(value, ns):
    if isinstance(value, Entity):
        return value._obj, value._label, value
    if isinstance(value, Method):
        return None, None, None
    for obj in REG.get("objects", []):
        if obj.get("enforce", True):
            continue
        for n in obj["names"]:
            if ns.get(n) is value:
                return obj, n, None
    return None, None, None


def _make_help(ns, me, unlocked):
    label_me = me or "courier"

    def is_open(obj, m):
        return unlocked is None or not obj.get("enforce", True) or m.get("unlocked_by") in unlocked

    def help(thing=None):  # noqa: A001 - substitui o help() do Python (que abriria um paginador)
        if thing is None:
            print("🛟 help(objeto) explica um objeto do jogo. Experimente:")
            for obj in REG.get("objects", []):
                names = [_fill(n, label_me) for n in obj["names"]
                         if _fill(n, label_me) in ns and not isinstance(ns[_fill(n, label_me)], _LockedObject)]
                if names:
                    print(f"  help({names[0]})  {obj['icon']} {obj['title_pt']}")
            print("Para ver só os nomes: print(dir(objeto)).")
            return
        if isinstance(thing, Method):
            m = thing._meta
            print(f"{thing._label}.{m['name']}{m.get('sig', '()')}: {m['doc_pt']}")
            print(f"  Exemplo: {_fill(m.get('example', ''), thing._label)}")
            return
        if isinstance(thing, _LockedObject):
            thing._err()
        obj, label, ent = _registry_for(thing, ns)
        if obj is None:
            doc = (getattr(thing, "__doc__", None) or "").strip().split("\n\n")[0]
            name = getattr(thing, "__name__", type(thing).__name__)
            print(f"{name}: {doc}" if doc else f"Não há ajuda em português para {thing!r}. Tente type(...) e dir(...).")
            return
        print(f"{obj['icon']} {label}: {obj['title_pt']}")
        print(f"   {_fill(obj.get('intro_pt', ''), label)}")
        methods = [m for m in obj["members"] if m["kind"] == "method" and is_open(obj, m)]
        attrs = [m for m in obj["members"] if m["kind"] == "attr" and is_open(obj, m)]
        if methods:
            print("Métodos (ações, chame com parênteses):")
            for m in methods:
                print(f"  {label}.{m['name']}{m.get('sig', '()')}  {m['doc_pt']}")
        if attrs:
            print("Atributos (características):")
            for m in attrs:
                tag = " (ao vivo: mude com =)" if m.get("live") else " (só leitura)" if m.get("readonly") else ""
                value = ""
                if ent is not None:
                    try:
                        value = f" = {getattr(ent, m['name'])!r}"
                    except Exception:  # noqa: BLE001
                        value = ""
                print(f"  {label}.{m['name']}{value}{tag}  {m['doc_pt']}")
        locked = [m for m in obj["members"] if not is_open(obj, m)]
        if locked:
            print(f"🔒 Mais {len(locked)} coisa(s) para liberar nas próximas missões.")

    help.__doc__ = "Explica um objeto do jogo em português. Ex.: help(courier)"
    return help
# O nome do jogador vira identificador no lado JS (src/game/api.ts, playerIdent) e chega pronto em `me`.
