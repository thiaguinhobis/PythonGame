"""Mundo do jogo em Python: a grade, o entregador (courier) e as regras.

O jogador nunca vê este arquivo. Ele só usa `courier.walk(3)` etc.
Cada comando que mexe no mundo vira uma "ação" numa fila; a interface
anima essa fila em 3D depois que o programa termina.

Coordenadas: x cresce para o leste, z cresce para o sul, y é a altura.
Linha 0 do mapa é a borda norte.
"""

# Direções: para onde cada "facing" aponta na grade (dx, dz)
DIRECTIONS = {"north": (0, -1), "east": (1, 0), "south": (0, 1), "west": (-1, 0)}
LEFT_OF = {"north": "west", "west": "south", "south": "east", "east": "north"}
RIGHT_OF = {v: k for k, v in LEFT_OF.items()}

# Letras do mapa de terreno
TERRAIN = {".": "floor", "#": "wall", "~": "gap", "=": "belt"}
BLOCKING_TERRAIN = {"wall", "belt"}
BLOCKING_OBJECTS = {"package", "counter", "npc", "door", "box"}

# Grade de copas de Miral: letra do mapa -> o que world.grid() mostra
GRID_KINDS = {"F": "fruit", "A": "apple", "G": "grape", "P": "pear", "~": "empty"}
FRUIT_KINDS = {"fruit", "apple", "grape", "pear"}

PT_DIRECTION_WORDS = {
    "esquerda": "left", "direita": "right", "izquierda": "left", "derecha": "right",
    "norte": "north", "sul": "south", "leste": "east", "oeste": "west",
}


class CourierError(Exception):
    """Erro do mundo (bateu na parede, comando errado...).

    Guarda a mensagem original em inglês (como um erro de verdade do Python)
    e a explicação do Pip em português.
    """

    def __init__(self, en, pt, kind="world", monster="🧱 Parede Teimosa"):
        super().__init__(en)
        self.pt = pt
        self.kind = kind
        self.monster = monster


class World:
    """Estado da cena: terreno, objetos, sensores e a fila de ações."""

    def __init__(self, scene, tracer=None, max_actions=2000, fuel_costs=None):
        scene = scene or {}
        self.scene_id = scene.get("id", "empty")
        rows = scene.get("map") or ["." * 8] * 6
        self.depth = len(rows)
        self.width = max(len(r) for r in rows)
        self.terrain = {}
        for z, row in enumerate(rows):
            for x in range(self.width):
                ch = row[x] if x < len(row) else "#"
                self.terrain[(x, z)] = TERRAIN.get(ch, "floor")
        self.objects = {}  # (x, z) -> dict do objeto
        for obj in scene.get("objects", []):
            o = dict(obj)
            x, z = o["at"]
            self.objects[(x, z)] = o
        # para quem cada pacote vai (None = qualquer destinatário)
        self.package_dest = {o["id"]: o.get("to") for o in self.objects.values() if o["type"] == "package"}
        start = scene.get("start", {"at": [0, 0], "facing": "east"})
        self.sensors = dict(scene.get("sensors", {}))
        self.machines = {m: False for m in scene.get("machines", [])}
        self.delivered = []  # ids dos pacotes entregues
        self.delivered_to = []  # ids de quem recebeu
        self.packages_total = sum(1 for o in self.objects.values() if o["type"] == "package")
        self.actions = []
        self.fuel_used = 0
        self.max_actions = max_actions
        self.fuel_costs = {"walk": 1, "turn": 1, "jump": 2, "pick_up": 1, "deliver": 1, "say": 0, "activate": 1,
                           "robot_move": 1, "collect": 1, "mark": 0, "read": 0, "guess": 1, "set": 0}
        self.fuel_costs.update(fuel_costs or {})
        self.tracer = tracer
        self.courier = Courier(self, start["at"], start.get("facing", "east"))
        carried = list(start.get("carrying", []))
        self.courier._carrying = carried
        for pid in carried:
            self.package_dest.setdefault(pid, None)
        self.packages_total += len(carried)
        # ---- Mundo 3 (Miral): robô R-07, copas com frutos, sensores em sequência, cofre ----
        self.grid_cells = {}
        for z, row in enumerate(rows):
            for x, ch in enumerate(row):
                self.grid_cells[(x, z)] = GRID_KINDS.get(ch, "leaf")
        self.fruit_weights = {tuple(int(v) for v in k.split(",")): w for k, w in scene.get("fruit_weights", {}).items()}
        self.collected = []      # (x, z) dos frutos colhidos
        self.marked = []         # (x, z) marcados pelo robô
        self.readings = list(scene.get("readings", []))
        self.secret = scene.get("secret")
        self.guesses = []
        r = scene.get("robot")
        self.robot = Robot(self, r["at"]) if r else Robot(self, [0, 0, 0])
        self.robot_start = self.robot._pos

    # ---- utilidades internas ----
    def _line(self):
        return self.tracer.current_line if self.tracer else None

    def _emit(self, kind, **data):
        if len(self.actions) >= self.max_actions:
            raise CourierError(
                f"Action limit reached ({self.max_actions} actions)",
                f"O Pardal cortou o turno: seu programa mandou mais de {self.max_actions} ações. "
                "Será que um comando está se repetindo sem parar?",
                kind="fuel", monster="⛽ Tanque Vazio")
        self.fuel_used += self.fuel_costs.get(kind, 1)
        data["type"] = kind
        data["line"] = self._line()
        data["fuel"] = self.fuel_used
        self.actions.append(data)

    def cell_kind(self, x, z):
        """O que existe na casa (x, z): o objeto, se houver, senão o terreno."""
        if not (0 <= x < self.width and 0 <= z < self.depth):
            return None
        obj = self.objects.get((x, z))
        if obj:
            return obj["type"]
        return self.terrain[(x, z)]

    def is_blocked(self, x, z):
        kind = self.cell_kind(x, z)
        return kind is None or kind in BLOCKING_TERRAIN or kind in BLOCKING_OBJECTS

    # ---- API pública do mundo (o jogador usa) ----
    def read(self, sensor_id):
        """Lê um sensor do mundo. Devolve número, texto ou None."""
        return self.sensors.get(sensor_id)

    def activate(self, machine_id):
        """Liga uma máquina do mundo."""
        if machine_id not in self.machines:
            raise CourierError(
                f"Unknown machine: {machine_id!r}",
                f"Não existe máquina chamada {machine_id!r} nesta cena.")
        self.machines[machine_id] = True
        self._emit("activate", machine=machine_id)

    def read_next(self):
        """Lê o próximo valor do sensor (um por vez). Quando acabam as leituras, devolve None."""
        value = self.readings.pop(0) if self.readings else None
        self._emit("read", value=value)
        return value

    def grid(self):
        """A grade de copas como lista de listas: "fruit"/"apple"/"grape"/"pear" (frutos), "leaf" (folha) ou "empty"."""
        h = max((z for _, z in self.grid_cells), default=-1) + 1
        w = max((x for x, _ in self.grid_cells), default=-1) + 1
        return [[self.grid_cells.get((x, z), "empty") for x in range(w)] for z in range(h)]

    def fruit_spots(self):
        """Lista das casas com fruto ainda não colhido, como [x, z], linha por linha."""
        return [[x, z] for (x, z), k in sorted(self.grid_cells.items(), key=lambda i: (i[0][1], i[0][0]))
                if k in FRUIT_KINDS and (x, z) not in self.collected]

    def guess(self, number):
        """Chuta o número do cofre: devolve "higher" (o segredo é maior), "lower" (é menor) ou "correct"."""
        if self.secret is None:
            raise CourierError("This scene has no vault", "Não tem cofre nesta cena.")
        if isinstance(number, bool) or not isinstance(number, int):
            raise CourierError(f"guess() expected an int, got {type(number).__name__}",
                               f"O cofre só aceita números inteiros. Você chutou {number!r}.", kind="type",
                               monster="📦 Pacote-Mímico")
        self.guesses.append(number)
        answer = "correct" if number == self.secret else "higher" if self.secret > number else "lower"
        self._emit("guess", n=number, answer=answer)
        return answer

    def all_delivered(self):
        return self.packages_total > 0 and len(self.delivered) == self.packages_total

    def summary(self):
        c = self.courier
        return {
            "courier": {"pos": list(c._pos), "facing": c._facing, "carrying": list(c._carrying)},
            "delivered": list(self.delivered),
            "packages_total": self.packages_total,
            "all_delivered": self.all_delivered(),
            "fuel": self.fuel_used,
            "machines": dict(self.machines),
            "robot": list(self.robot._pos),
            "collected": [list(c) for c in self.collected],
            "marked": [list(m) for m in self.marked],
            "guesses": list(self.guesses),
        }

    def __repr__(self):
        return f"<Mundo {self.scene_id} {self.width}x{self.depth}>"


class Courier:
    """O entregador. Todos os métodos estão em inglês, como uma API de verdade."""

    def __init__(self, world, at, facing):
        self._world = world
        self._pos = (at[0], 0, at[1])
        self._facing = facing
        self._carrying = []

    # ---- leitura de estado ----
    @property
    def position(self):
        """Posição atual como (x, y, z)."""
        return self._pos

    @property
    def facing(self):
        """Para onde o entregador olha: "north", "south", "east" ou "west"."""
        return self._facing

    def _front(self, distance=1):
        dx, dz = DIRECTIONS[self._facing]
        x, _, z = self._pos
        return x + dx * distance, z + dz * distance

    # ---- comandos ----
    def walk(self, steps=1):
        """Anda `steps` passos para a frente."""
        if isinstance(steps, bool) or not isinstance(steps, int):
            if isinstance(steps, str):
                pt = (f"courier.walk() precisa de um número inteiro, mas recebeu o texto {steps!r}. "
                      f"Tire as aspas: courier.walk({steps.strip()})" if steps.strip().isdigit() else
                      f"courier.walk() precisa de um número inteiro de passos, mas recebeu o texto {steps!r}.")
                raise CourierError(f"walk() expected an int, got str {steps!r}", pt, kind="type",
                                   monster="📦 Pacote-Mímico")
            if isinstance(steps, float):
                raise CourierError(
                    f"walk() expected an int, got float {steps!r}",
                    f"Passos são inteiros: o entregador não anda {steps} passos. Use um número sem ponto, como {int(steps)}.",
                    kind="type", monster="📦 Pacote-Mímico")
            raise CourierError(f"walk() expected an int, got {type(steps).__name__}",
                               f"courier.walk() precisa de um número inteiro, mas recebeu {type(steps).__name__}.",
                               kind="type", monster="📦 Pacote-Mímico")
        if steps < 0:
            raise CourierError(f"walk() got a negative number: {steps}",
                               "O entregador não anda de ré. Para voltar, vire com courier.turn() e ande para a frente.",
                               kind="value")
        w = self._world
        for _ in range(steps):
            nx, nz = self._front()
            kind = w.cell_kind(nx, nz)
            if kind == "gap":
                w._emit("fall", at=list(self._pos), to=[nx, 0, nz])
                raise CourierError(
                    f"Courier fell into a gap at ({nx}, 0, {nz})",
                    f"Cuidado! Tem um vão em ({nx}, 0, {nz}). Use courier.jump() para pular por cima.",
                    kind="fall", monster="🕳️ Vão Faminto")
            if w.is_blocked(nx, nz):
                w._emit("bump", at=list(self._pos), to=[nx, 0, nz])
                what = {None: "a parede do salão", "wall": "uma pilha de caixas", "belt": "a esteira",
                        "package": "um pacote", "counter": "o balcão", "npc": "uma pessoa",
                        "door": "uma porta fechada", "box": "uma caixa"}.get(kind, kind)
                raise CourierError(
                    f"Courier bumped into {kind or 'the wall'} at ({nx}, 0, {nz})",
                    f"Pou! O entregador bateu em {what} ao tentar ir para ({nx}, 0, {nz}). "
                    f"Ele estava em {self._pos} olhando para {self._facing!r}.",
                    kind="bump")
            old = self._pos
            self._pos = (nx, 0, nz)
            w._emit("walk", **{"from": list(old), "to": list(self._pos)})

    def turn(self, direction):
        """Vira para "left" (esquerda) ou "right" (direita)."""
        if not isinstance(direction, str):
            raise CourierError(f"turn() expected 'left' or 'right', got {direction!r}",
                               'courier.turn() precisa de um texto: "left" ou "right" (com aspas).', kind="type")
        d = direction.strip().lower()
        if d in PT_DIRECTION_WORDS:
            en = PT_DIRECTION_WORDS[d]
            raise CourierError(f"turn() got an unknown direction: {direction!r}",
                               f'A API do entregador é em inglês: use "{en}" em vez de "{direction}".',
                               kind="value")
        if d not in ("left", "right"):
            raise CourierError(f"turn() got an unknown direction: {direction!r}",
                               f'courier.turn() só entende "left" ou "right". Você mandou {direction!r}.',
                               kind="value")
        old = self._facing
        self._facing = LEFT_OF[old] if d == "left" else RIGHT_OF[old]
        self._world._emit("turn", **{"from": old, "to": self._facing, "dir": d})

    def jump(self):
        """Pula por cima da casa da frente e cai duas casas adiante."""
        w = self._world
        mid = self._front(1)
        land = self._front(2)
        mid_kind = w.cell_kind(*mid)
        if mid_kind is None or mid_kind in ("wall", "door", "npc", "counter"):
            w._emit("bump", at=list(self._pos), to=[mid[0], 0, mid[1]])
            raise CourierError("Courier cannot jump over that", "Alto demais para pular! Só dá para pular vãos e chão livre.",
                               kind="bump")
        if w.is_blocked(*land) or w.cell_kind(*land) == "gap":
            w._emit("bump", at=list(self._pos), to=[land[0], 0, land[1]])
            raise CourierError("No safe place to land", f"Não há onde cair em ({land[0]}, 0, {land[1]}).", kind="bump")
        old = self._pos
        self._pos = (land[0], 0, land[1])
        w._emit("jump", **{"from": list(old), "to": list(self._pos)})

    def say(self, text=""):
        """Mostra um balão de fala com o texto."""
        self._world._emit("say", text=str(text)[:120])

    def look(self):
        """O que há na casa da frente: "floor", "wall", "gap", "package", "counter"... ou None."""
        return self._world.cell_kind(*self._front())

    def pick_up(self):
        """Pega o pacote que está na casa da frente."""
        w = self._world
        fx, fz = self._front()
        obj = w.objects.get((fx, fz))
        if not obj or obj["type"] != "package":
            w._emit("fumble", at=list(self._pos))
            raise CourierError("There is no package in front of the courier",
                               f"Não tem pacote na frente do entregador (ele olha para ({fx}, 0, {fz})). "
                               "Fique de frente para o pacote antes de pegar.", kind="pick")
        del w.objects[(fx, fz)]
        self._carrying.append(obj["id"])
        w._emit("pick_up", package=obj["id"], at=[fx, 0, fz])

    def deliver(self):
        """Entrega um pacote para o destinatário (balcão ou pessoa) da frente."""
        w = self._world
        fx, fz = self._front()
        target = w.objects.get((fx, fz))
        if not self._carrying:
            w._emit("fumble", at=list(self._pos))
            raise CourierError("The courier is not carrying any package",
                               "As mãos estão vazias! Pegue o pacote com courier.pick_up() antes de entregar.",
                               kind="deliver")
        if not target or target["type"] not in ("counter", "npc"):
            w._emit("fumble", at=list(self._pos))
            raise CourierError("Nobody in front of the courier to receive the package",
                               f"Não tem ninguém para receber em ({fx}, 0, {fz}). Fique de frente para o balcão ou a pessoa.",
                               kind="deliver")
        # entrega o primeiro pacote endereçado a este destinatário (ou qualquer um sem destino)
        chosen = None
        for pid in self._carrying:
            dest = w.package_dest.get(pid)
            if dest in (None, target.get("id")):
                chosen = pid
                break
        if chosen is None:
            raise CourierError("Wrong recipient for this package",
                               f"Esse pacote não é para {target.get('label', target.get('id'))}. Confira a etiqueta!",
                               kind="deliver")
        self._carrying.remove(chosen)
        w.delivered.append(chosen)
        w.delivered_to.append(target.get("id"))
        w._emit("deliver", package=chosen, to=target.get("id"), at=[fx, 0, fz])

    def __repr__(self):
        return f"<Entregador em {self._pos} olhando para {self._facing!r}>"

    def __dir__(self):
        return ["walk", "turn", "jump", "say", "look", "pick_up", "deliver", "position", "facing"]




def _num(v, name):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise CourierError(f"{name} expected a number, got {type(v).__name__}",
                           f"{name} precisa de números, mas recebeu {v!r}.", kind="type", monster="📦 Pacote-Mímico")
    return v


class Robot:
    """R-07, o robô coletor de Miral. Em Miral tudo flutua: as posições são float (passos de 0.5)."""

    def __init__(self, world, at):
        self._world = world
        self._pos = tuple(float(v) for v in at)
        self._bag = []

    @property
    def position(self):
        """Posição atual como (x, y, z)."""
        return self._pos

    @property
    def x(self):
        return self._pos[0]

    @property
    def y(self):
        """A altura do robô."""
        return self._pos[1]

    @property
    def z(self):
        return self._pos[2]

    def _go(self, to):
        old = self._pos
        self._pos = tuple(round(v, 6) for v in to)
        self._world._emit("robot_move", **{"from": list(old), "to": list(self._pos)})

    def move(self, dx, dy, dz):
        """Move o robô dx para o leste, dy para cima e dz para o sul (pode ser float, como 0.5)."""
        for v in (dx, dy, dz):
            _num(v, "robot.move()")
        if max(abs(dx), abs(dy), abs(dz)) > 2:
            raise CourierError("robot.move() step too big",
                               "O R-07 só dá passos de até 2 de cada vez. Use um loop para ir mais longe.", kind="value")
        x, y, z = self._pos
        self._go((x + dx, y + dy, z + dz))

    def goto(self, x, z):
        """Voa até a copa (x, z) da grade, na mesma altura."""
        _num(x, "robot.goto()"); _num(z, "robot.goto()")
        if (x, z) not in self._world.grid_cells:
            raise CourierError(f"robot.goto({x}, {z}) is outside the grid",
                               f"A copa ({x}, {z}) não existe: a grade vai de (0, 0) até "
                               f"({max(c[0] for c in self._world.grid_cells)}, {max(c[1] for c in self._world.grid_cells)}).",
                               kind="index", monster="🌀 Portal Um-a-Mais")
        self._go((float(x), self._pos[1], float(z)))

    def _cell(self):
        return (int(round(self._pos[0])), int(round(self._pos[2])))

    def collect(self):
        """Colhe o fruto da copa onde o robô está. Devolve o peso em kg (ou None se não houver fruto)."""
        w = self._world
        c = self._cell()
        if w.grid_cells.get(c) not in FRUIT_KINDS or c in w.collected:
            w._emit("collect", at=[c[0], c[1]], ok=False)
            return None
        w.collected.append(c)
        weight = w.fruit_weights.get(c, 0.3)
        self._bag.append(weight)
        w._emit("collect", at=[c[0], c[1]], ok=True, weight=weight)
        return weight

    def mark(self):
        """Marca a copa onde o robô está (fica brilhando na cena)."""
        c = self._cell()
        if c not in self._world.marked:
            self._world.marked.append(c)
        self._world._emit("mark", at=[c[0], c[1]])

    def home(self):
        """Volta para a base (onde começou)."""
        self._go(self._world.robot_start)

    def __repr__(self):
        return f"<R-07 em {self._pos}>"

    def __dir__(self):
        return ["move", "goto", "collect", "mark", "home", "position", "x", "y", "z"]
