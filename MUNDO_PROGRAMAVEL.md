# MUNDO PROGRAMÁVEL: tudo que o jogador escreve muda o jogo
### Especificação · complemento do GAME_DESIGN.md (reforça o pilar "código é o único controle")

> **Ideia central:** o jogo não é "um curso com cenário 3D". O **mundo inteiro é um objeto Python vivo**. O jogador progride **só** escrevendo código: andar, pular, abrir portas, comprar selos, viajar, conversar, ensinar habilidades ao personagem. Tudo o que ele escreve aparece **na hora, na tela**.
>
> **Lembrete:** o jogador começa do zero absoluto. Os poderes aparecem aos poucos, **na mesma ordem do CURRICULUM.md**. Nunca exigir algo que ainda não foi ensinado.

> **Status (04/12/2026):** ☑ registro único, personagem com o nome do jogador, atributos ao vivo (uniforme, boné, altura, nave), `help()`/`dir()`, autocompletar, Manual automático, cadeados, W0-05b e Oficina do Pardal (fase F11a). ☐ Livro de Habilidades (Mundo 4), eventos (Mundo 5), `shop.buy`, `pardal.fly_to`, portas e pontes. Obs.: o nome vira objeto na W0-05b (depois da primeira entrega), não na W0-03, para não ensinar objeto antes de função.

---

## 1. O personagem tem o nome do jogador (no código)
- Na missão do crachá (W0-03), quando o jogador escreve `courier_name = "Thiago"`, o jogo cria um objeto Python com o **nome do jogador convertido em identificador válido**:
  - `"Thiago"` → `thiago`
  - `"João Pedro"` → `joao_pedro` (minúsculas, sem acento, espaço vira `_`)
  - Nome que começa com número ou é palavra reservada (`"for"`) → prefixo `p_` (e o Pip explica o porquê: é aula de regras de nomes!)
- **Cartão do Pip:** "A partir de agora, no código, você se chama `thiago`. Experimente: `thiago.walk(1)`."
- `courier` continua existindo como apelido do mesmo objeto (para os enunciados genéricos), mas o jogo **incentiva usar o próprio nome**.
- Se o jogador mudar o nome no crachá depois, o identificador muda junto (e as missões aceitam os dois).

## 2. Tudo no mundo é um objeto com métodos e atributos
Cada coisa do jogo é um objeto Python exposto ao jogador:

| Objeto | Exemplos de métodos | Exemplos de atributos que mudam a tela ao vivo |
|---|---|---|
| `thiago` (o personagem) | `walk(n)`, `turn("left")`, `jump()`, `say(texto)`, `look()`, `pick_up()`, `deliver()`, `wave()`, `sit()` | `uniform_color`, `height`, `has_cap`, `voice`, `position`, `facing` |
| `pardal` (a nave) | `fly_to("Tarsis")`, `land()`, `honk()` | `color`, `name`, `fuel`, `lights_on` |
| `pip` (drone) | `scan()`, `light(cor)`, `follow(alvo)` | `color`, `mood` |
| `shop` (Tia Nanda) | `list_items()`, `buy("Repetição")`, `price("Caixa")` | `tips` (gorjetas do jogador, só leitura) |
| `world` (o mundo atual) | `read(sensor)`, `activate(maquina)`, `place(bloco, x, y, z)` | `weather`, `time_of_day`, `width`, `depth` |
| `door`, `bridge`, `pump`, `robot`... | `open()`, `extend()`, `start()`, `move(dx,dy,dz)` | `is_open`, `length`, `running` |
| `bag` (mochila) | `append`, `remove`... (é uma lista de verdade, a partir do Mundo 3) | conteúdo aparece nas costas do personagem |

**Regras:**
- **Mudou um atributo, a tela muda.** `pardal.color = "red"` pinta a nave na hora. `thiago.has_cap = False` tira o boné. `world.time_of_day = "night"` (onde permitido) escurece o cenário.
- **Chamou um método, acontece uma ação animada.** `thiago.jump()` faz o personagem pular de verdade, com som.
- **Alguns atributos são só leitura** (ex.: `shop.tips`, `thiago.position`). Tentar mudar dá um erro amigável: "Bela tentativa! Gorjeta não se cria do nada 😄".

## 3. Descobrir o que dá para fazer (aprender explorando)
Para um iniciante, saber **o que existe** é metade do caminho:
- `help(thiago)` mostra, em português simples, as ações liberadas até agora, com um exemplo de cada.
- `dir(thiago)` lista os nomes (é a função real do Python, filtrada para mostrar só o que é do jogo).
- **Autocompletar:** ao digitar `thiago.`, o editor mostra **só os métodos já liberados**, com uma descrição curta.
- **Ação ainda não liberada:** `thiago.fly()` → "O Thiago ainda não sabe voar. Ações disponíveis: `walk`, `turn`, `jump`... 🔒 `fly` libera no Mundo 3."
- **Erro de digitação:** `thiago.wlak(1)` → "`wlak` não existe. Quis dizer `walk`?" (sugestão com `difflib`).
- Cada método novo, ao ser liberado, ganha uma página automática no **Manual do Entregador**.

## 4. Ensinar habilidades (funções do jogador viram poderes do jogo)
A partir do Mundo 4 (quando `def` é ensinado), o jogador **cria habilidades** que o jogo passa a usar:

### 4.1 Habilidades
- O jogador escreve:
  ```python
  def hop_twice():
      thiago.jump()
      thiago.jump()
  ```
- O jogo detecta a função nova, mostra "✨ Nova habilidade: `hop_twice`" e a guarda no **Livro de Habilidades**, uma biblioteca pessoal que fica salva entre missões e mundos.
- Nas missões seguintes, `hop_twice()` já está disponível sem precisar reescrever.
- No Mundo 7 (módulos), o Livro de Habilidades vira um módulo real: `from habilidades import hop_twice`. Isso ensina a ideia de módulo com código que o próprio jogador escreveu.

### 4.2 Fases que exigem uma habilidade
- Exemplo: "Há 3 vãos no caminho. O portão só abre se existir uma habilidade chamada `cross_gap` que faça o Thiago passar por um vão." O teste chama `cross_gap()` em várias situações.
- O enunciado diz **o nome e o que a função deve fazer**, nunca o código. É o formato de uma tarefa profissional ("implemente esta função").

### 4.3 Comportamentos (o jogo chama as suas funções)
A partir do Mundo 5, algumas fases funcionam por **eventos**: o mundo roda sozinho e **chama funções do jogador** quando algo acontece:
```python
def on_gap():          # o jogo chama quando há um vão à frente
    thiago.jump()

def on_package(pkg):   # o jogo chama quando o Thiago encontra um pacote
    if pkg.weight <= 5:
        thiago.pick_up()

def on_npc(npc):       # o jogo chama quando alguém fala com o Thiago
    return "Boa tarde!"   # o que a função devolve vira a fala do Thiago
```
- O jogador aperta ▶ e assiste ao personagem agir **sozinho**, seguindo as regras que ele escreveu. É a sensação de "programar um robô", como em jogos de automação.
- **Pip testa o comportamento** em vários mapas diferentes (variações), o que obriga regras genéricas.
- Eventos disponíveis aumentam com o currículo: `on_step`, `on_gap`, `on_wall`, `on_package`, `on_npc`, `on_sensor(value)`, `on_storm`, `on_enemy`.

### 4.4 Ferramentas para os moradores
- Algumas missões pedem uma função que **um NPC vai usar na cena**. Exemplo em Tarsis: `split_water(total, people)`. A Anciã Sora "usa" a função em 5 bairros diferentes, e os resultados aparecem como baldes enchendo na tela.
- **Os testes viram cena:** cada caso de teste é um morador usando a ferramenta. Teste que falha = morador confuso, com o balão "Ué, sobrou água?".

## 5. Progressão só por código
| Ação no jogo | Como se faz |
|---|---|
| Andar, pular, pegar, entregar | métodos do personagem (`thiago.walk(1)`) |
| Abrir uma porta | condição certa (`if world.read("senha") == "TR42": door.open()`) |
| Atravessar um rio | loop que constrói a ponte (`for i in range(10): world.place("box", i, 0, 0)`) |
| Responder um NPC | `thiago.say("...")` no começo; depois, valor devolvido por função (`on_npc`) |
| Escolhas da história | variável ou retorno (`decision = "listen"`) |
| Comprar um selo | `shop.buy("Repetição")` |
| Viajar para outro mundo | `pardal.fly_to("Vela")` (só para mundos já liberados) |
| Personalizar personagem e nave | atributos (`thiago.uniform_color = "teal"`, `pardal.name = "Pardalzinho"`) |
| Abrir um pacote misterioso | decodificar o conteúdo com código (fatias, `split`, dicionários) |

**Exceção (só por usabilidade):** os menus de sistema (configurações, volume, salvar/carregar, sair) continuam com clique. **Tudo dentro do mundo é código.**

## 6. Modo Livre (Oficina do Pardal)
- Área de **sandbox** no hub, liberada depois da W0-05.
- Um console em que **qualquer código liberado** age no mundo, sem missão, sem teste e sem pressão: fazer o Thiago dançar com um loop, pintar a nave, criar escadas de blocos, testar uma habilidade nova.
- **Desafios opcionais** aparecem na parede da oficina: "Faça o Thiago andar em espiral", "Escreva seu nome com blocos".
- Por que importa: iniciante aprende muito **brincando sem medo de errar**. Tudo que for criado na oficina pode virar foto (captura de tela) para compartilhar.

## 7. Arquitetura (como implementar de forma genérica)
Para isso funcionar **em todo o jogo** sem código especial por missão:

1. **Registro de API único (fonte de verdade):** um arquivo `content/api/registry.json` (ou TS) descreve cada objeto, método e atributo:
   ```json
   {"object": "player", "method": "jump", "args": [],
    "unlocked_by": "W0-05", "action": "jump", "cost_fuel": 1,
    "doc_pt": "Faz o personagem pular um bloco à frente.",
    "example": "thiago.jump()"}
   ```
   Daí saem automaticamente: as classes Python, o `help()`, o autocompletar, as páginas do Manual, as mensagens de "ainda não liberado" e o custo de combustível.
2. **Classes Python geradas** no worker a partir do registro (`Entity` base com `__getattr__`/`__setattr__` controlados). Métodos registram uma **ação** numa fila; atributos registram uma **mudança de estado**.
3. **Simulação no Python, animação no JS:** o Python simula o mundo de forma determinística (posição, colisão, combustível, eventos) e devolve a fila de ações + o estado final. O JS só anima e atualiza a interface.
4. **Atualização ao vivo:** depois de cada execução, o JS compara o estado novo com o anterior (*diff*) e atualiza **só o que mudou** (cor, posição, inventário, HUD).
5. **Habilidades do jogador:** depois de rodar, o worker inspeciona o namespace e pega as funções **definidas pelo jogador** (`inspect`), salva o **código-fonte** no save (Livro de Habilidades) e as reinjeta nas próximas execuções.
6. **Eventos:** um laço de simulação em Python, a cada passo do mundo, chama o *hook* correspondente (`on_gap()` etc.) se o jogador o definiu. Tem limite de passos por chamada (o rastreador de loop infinito vale aqui também) e o erro dentro do hook é traduzido como qualquer outro.
7. **Bloqueios:** um método não liberado lança um `LockedError` amigável (não é exceção real do Python que o iniciante precise entender, mas a mensagem ensina).
8. **Validador de conteúdo:** checar que toda missão só usa métodos liberados até ela (pelo registro) e que toda solução de referência roda no simulador.

## 8. Mudanças no currículo (encaixe)
| Onde | O que muda |
|---|---|
| W0-03 Crachá | cria o objeto com o nome do jogador e explica o identificador |
| W0-05 Primeira entrega | usa `thiago.walk()` em vez de `courier.walk()` (os dois funcionam) |
| W0-05 em diante | **Oficina do Pardal** (Modo Livre) liberada |
| W0 (loja) | comprar selo passa a ser `shop.buy(...)`, com uma missão curta ensinando |
| W1 em diante | viajar com `pardal.fly_to(...)` |
| W2 | portas e máquinas abrem com condições (`if ...: door.open()`) |
| W3 | pontes, escadas e robôs com loops; `bag` é lista de verdade |
| W4 | **Livro de Habilidades**: funções do jogador viram poderes; fases exigem habilidades com nome |
| W5 em diante | **Comportamentos por eventos** (`on_gap`, `on_package`, `on_npc`...) |
| W7 | Livro de Habilidades vira módulo importável |
| W9 | o personagem vira uma classe que o jogador estende: `class MyCourier(Courier)` com métodos próprios |

## 9. Critérios de aceite
- `thiago.walk(1)` anima o personagem (com o nome do jogador).
- Mudar `pardal.color` ou `thiago.uniform_color` atualiza a cena sem recarregar.
- `help(thiago)` e o autocompletar mostram só o que está liberado.
- Uma função criada pelo jogador aparece no Livro de Habilidades e funciona na missão seguinte.
- Uma fase de comportamento (`on_gap`) roda em 3 mapas diferentes.
- O validador confirma que nenhuma missão usa método ainda bloqueado.
