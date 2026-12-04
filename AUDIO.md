# AUDIO: Correio da Trama
### Trilhas, efeitos sonoros e vozes dos personagens · complemento da seção 10 do GAME_DESIGN.md

> **Resumo para o Claude Code:**
> 1. **Toda a música e todos os efeitos do MVP são sintetizados em código** (Web Audio API via **Tone.js**, licença MIT). Assim não há arquivos para baixar nem licença para checar.
> 2. **Vozes estilo "bip por letra"** (técnica popularizada por Undertale): texto aparecendo letra por letra, com um bip curto e afinado diferente para cada personagem. **Vozes originais:** usar a técnica, sem copiar nenhum som de outro jogo.
> 3. Opcional depois: trocar faixas sintetizadas por músicas **CC0** de bancos gratuitos (lista na seção 6), registrando tudo em `CREDITS.md`.

---

## 1. Princípios
- **Cada lugar e cada momento tem a sua trilha** (hub, mapa, cada mundo, boss, vitória, Desafio do Dia).
- **Cada ação tem som**: rodar código, passo do entregador, entrega, erro, estrela, compra na loja.
- **Áudio nunca atrapalha o estudo:** volume baixo por padrão, a música abaixa sozinha enquanto o jogador digita (*ducking*) e há controle separado para música, efeitos e vozes.
- **Leve:** síntese em tempo real, sem arquivos grandes, funcionando no celular.

## 2. Trilha por lugar (música sintetizada, em loop)

Estilo geral: **chiptune moderno / synth suave**, com melodias simples, loops de 30 a 90 s e transição suave (crossfade de 1 s) entre faixas.

| Faixa | Quando toca | Clima | Andamento | Instrumentos (síntese) |
|---|---|---|---|---|
| `title` | Tela de título | Aventura, partida da nave | 100 BPM | lead square + pad + baixo triangle |
| `agency` | Agência Central (hub) | Agitado e simpático, escritório movimentado | 112 BPM | marimba sintetizada, baixo pulsante |
| `trama_map` | Mapa da Trama | Espacial, contemplativo | 80 BPM | pad longo + arpejo lento + sinos |
| `w1_tarsis` | Tarsis | Deserto, calor, escala árabe/frígia | 92 BPM | lead com vibrato, percussão de mão |
| `w2_vela` | Vela | Ventos, campo aberto, alegre | 120 BPM | flauta sintetizada, cordas pizzicato |
| `w3_miral` | Miral | Floresta flutuante, mágico, leve | 96 BPM | sinos, harpa, pad com reverb |
| `w4_nym` | Nym | Submarino, abafado, misterioso (filtro passa-baixa) | 76 BPM | pad aquoso, bolhas como percussão |
| `w5_caligo` | Caligo | Tempestade, urgência, neon | 128 BPM | baixo sawtooth, bateria eletrônica |
| `w6_castle` | Castelo das Portas | Gótico, curioso, um pouco cômico | 88 BPM | órgão sintetizado, cravo |
| `w7_orun` | Orun | Estudioso, estrelado, calmo | 84 BPM | piano elétrico, pad estelar |
| `w8_terra` | Terra | Lo-fi, "estudar no quarto" | 72 BPM | piano lo-fi, batida suave |
| `w9_hangar` | Encomendas Especiais | Oficina, produtivo, confiante | 104 BPM | baixo funk, clap, metais sintetizados |
| `w10_station` | Estação da Trama | Tenso, high-tech | 110 BPM | arpejos rápidos, pad escuro |
| `boss` | Qualquer boss (variação por mundo: mesma base, timbre do mundo) | Ação | 140 BPM | lead agressivo, baixo rápido, bateria |
| `boss_eco` | Boss final O Eco | Épico, repetitivo de propósito (o Eco repete) | 132 BPM | camadas que entram uma a uma |
| `daily` | Desafio do Dia | Leve, curto, motivador | 116 BPM | jingle em loop |
| `victory` | Missão concluída (não é loop, 3 a 5 s) | Festa | — | fanfarra curta |
| `world_restored` | Mundo reconectado à Trama | Emocionante (8 a 12 s) | — | tema do mundo em versão triunfal |
| `ending_federated` / `ending_central` | Finais | Calmo/caloroso × solene | — | — |

**Música adaptativa (simples):**
- **Camadas por intensidade:** durante a fase Criar, só pad e baixo (pouca distração). Ao rodar o código, entra a melodia. No boss, a bateria intensifica conforme a vida do boss cai.
- **Ducking:** com o editor focado e o jogador digitando, a música cai para 40% do volume.
- **Tema do jogo:** um motivo melódico de 4 notas aparece em todas as faixas (identidade sonora).

## 3. Efeitos sonoros (síntese estilo sfxr)
Gerados com Tone.js ou com presets estilo **jsfxr** (gerador de efeitos 8-bit em JavaScript).

| Evento | Som |
|---|---|
| ▶ Rodar código | "clique + whoosh" curto subindo |
| Cada linha executada no passo a passo | tique bem baixinho |
| Passo do entregador | passo leve, com timbre que muda por mundo (areia, grama, água, pedra) |
| Pegar pacote / entregar | "pop" / sininho de entrega |
| Teste passou | blip ascendente |
| Teste falhou | blip descendente suave (nunca punitivo) |
| Erro de Python | glitch curto (20 ms de ruído + queda de pitch) |
| Estrela ganha | três notas (1, 2 ou 3 conforme as estrelas) |
| Gorjeta | moedinhas |
| Compra de selo | carimbo + brilho |
| Boss perde vida | estilhaço |
| Boss derrotado | explosão de brilho + acorde maior |
| Nave decolando / portal | ronco subindo + túnel com *sweep* de filtro |
| Abrir o Manual / cartões | virar página |
| Sequência de dias 🔥 | fogo crepitando curto |
| Loop infinito (Carrossel) | música de carrossel acelerando e "travando" |

## 4. Vozes dos personagens (texto letra por letra + bip)

### 4.1 Como funciona
1. O texto do balão aparece **letra por letra** (efeito máquina de escrever).
2. A cada **2 letras** visíveis, toca um **bip curto** (40 a 70 ms) com o timbre do personagem.
3. **Sem bip** em espaços e pontuação.
4. **Pausas:** `,` = 120 ms; `.` `!` `?` = 300 ms; `...` = 150 ms por ponto. Isso dá ritmo de fala.
5. **Variação natural:** o pitch de cada bip varia ±1 semitom aleatoriamente (ou derivado da letra, para soar como uma "língua" própria), para não ficar robótico.
6. **Controles:** clicar/tocar ou Espaço/Enter **completa a frase na hora**; outro clique avança. Configuração de velocidade do texto (lenta/normal/rápida/instantânea) e "vozes ligadas/desligadas".
7. **Efeitos de texto** (marcação simples no texto do diálogo):
   - `{shake}...{/shake}`: letras tremendo (bosses, susto)
   - `{wave}...{/wave}`: letras ondulando (Miral, Nym)
   - `{slow}...{/slow}`: digitação lenta (suspense)
   - `{color=#hex}...{/color}`: destaque (termos de Python ficam coloridos, como `print`)
   - `{pause=500}`: pausa dramática
8. **Código no diálogo** (entre crases) aparece **inteiro de uma vez**, em fonte monoespaçada, com um "blip de código" diferente.

### 4.2 Vozes de cada personagem (todas originais, sintetizadas)
| Personagem | Forma de onda | Pitch base | Intervalo | Personalidade sonora |
|---|---|---|---|---|
| **Jogador** | triangle | médio (A4) | a cada 2 letras | neutro e simpático; o jogador pode escolher no crachá entre 3 vozes: `voice = "low" / "mid" / "high"` (mais um parâmetro de código!) |
| **Pip** | square com *pitch bend* para cima no fim | agudo (E5) | a cada 2 letras | bip eletrônico curioso, com "trinado" quando está animado |
| **Chefe Marga** | sawtooth curto e seco | médio-grave (D4) | **a cada letra** (fala rápido!) | apressada; texto 1.5× mais rápido |
| **Seu Bento** | sine com vibrato lento | grave (G3) | a cada 3 letras | calmo; texto 0.7× mais lento, pausas longas |
| **Zeno** | square fino (*pulse width* 12%) | agudo-médio (C5) | a cada 2 letras | convencido; um bip extra "metálico" ao final de cada frase |
| **Tia Nanda** | triangle com leve *chorus* | médio-agudo (F4) | a cada 2 letras | acolhedora, com um "hm!" no começo das falas |
| **Anciã Sora** (Tarsis) | sine | grave-médio (A3) | a cada 3 letras | sábia, com um leve eco |
| **Seu Tião** (Vela) | triangle, levemente desafinado | grave (F3) | a cada 2 letras | interiorano e resmungão |
| **R-07** (Miral) | square com *bitcrush* | variável (pula entre 2 notas) | a cada letra | robô fofo com amnésia, bipes que "falham" às vezes |
| **Maré** (Nym) | **sem bip** (é o mundo do silêncio): em vez de som, o balão pulsa em cores | — | — | coerente com a regra de Nym |
| **Comandante Brasa** (Caligo) | sawtooth com distorção leve | grave (E3) | a cada 2 letras | autoritária, frases curtas |
| **Porta 13** (Castelo) | "rangido" (ruído filtrado curto) | — | a cada 3 letras | porta que fala rangendo |
| **Arquivista Nox** (Orun) | sine com tremolo | médio (C4) | a cada 2 letras | velhinho distraído, com pausas no meio da frase |
| **MATRIZ** | sine pura, sem variação de pitch | médio-agudo (B4) fixo | a cada 2 letras | perfeita demais: **zero variação** (contraste com os vivos) |
| **O Eco** | a voz do jogador **repetida com atraso** (*delay*) e invertida | — | — | repete as próprias palavras, inquietante |
| **Bosses** | cada um com timbre próprio, mais grave e com `{shake}` | — | — | — |

### 4.3 Implementação sugerida
```ts
// Pseudocódigo do componente DialogueBox
type Voice = { wave: OscillatorType | "noise"; basePitch: string; every: number;
               durationMs: number; speed: number; jitterSemitones: number };

async function typeLine(text: string, voice: Voice) {
  let visible = 0;
  for (const ch of parseMarkup(text)) {        // trata {shake}, {pause}, crases etc.
    showNextChar(ch);
    visible++;
    if (isLetterOrDigit(ch) && visible % voice.every === 0) playBlip(voice, ch);
    await wait(delayFor(ch, voice.speed));      // pausas em , . ! ?
    if (skipRequested) { showAll(); break; }
  }
}
// playBlip: Tone.Synth (ou OscillatorNode) com envelope curto
// (attack 2 ms, decay 40 ms, sustain 0); pitch = base ± jitter.
// Um único synth reutilizado por personagem (não criar nó novo por letra).
```
- **Desbloqueio de áudio no celular:** navegadores só liberam som depois de um toque do usuário. A tela de título tem "Toque para começar" e chama `Tone.start()`.
- **Pool de vozes** pré-criado ao entrar numa cena, para não haver atraso no primeiro bip.

## 5. Organização técnica
- **Módulo `/src/audio`:** `music.ts` (faixas, camadas, crossfade, ducking), `sfx.ts` (efeitos), `voices.ts` (bips), `mixer.ts` (volumes: master, música, efeitos, vozes, persistidos no save).
- **Faixas em código:** cada faixa é um arquivo `tracks/w1_tarsis.ts` com sequência de notas, instrumentos e camadas, fácil de ajustar.
- **Configurações:** sliders de volume, "silenciar tudo", "vozes ligadas", velocidade do texto e "reduzir sons repetitivos" (acessibilidade).
- **Desempenho:** limite de polifonia, pausar a música quando a aba fica em segundo plano e no "modo leve" usar menos camadas.

## 6. Se quiser músicas "de verdade" depois (opcional)
Bancos gratuitos para trocar faixas sintetizadas ou somar efeitos (verificar a licença **de cada arquivo** e registrar em `CREDITS.md`):
- **Kenney** (kenney.nl): pacotes de áudio CC0, incluindo o *Music Jingles* (85 arquivos, CC0)
- **OpenGameArt.org**: filtrar por CC0; tem coleções de música chiptune e RPG e um pacote de **amostras de voz para diálogo** (CC0)
- **Pixabay Music**: uso comercial sem atribuição (licença própria; não redistribuir o arquivo solto)
- **Freesound** (filtro CC0): efeitos específicos
- **Incompetech**: muita variedade, mas exige crédito (CC-BY 4.0)
- **itch.io** (tag audio, gratuitos): pacotes de música em loop; licença varia por pacote

Arquivos externos vão em `/public/audio/`, em `.ogg` + `.mp3` (compatibilidade), com no máximo 1 MB por faixa e carregamento sob demanda por mundo.

## 7. Fase de entrega
- **Na F1:** módulo de áudio + `DialogueBox` com bips (vozes do Pip, da Marga e do Bento) + efeitos de rodar/erro/teste.
- **Na F2:** faixas `title`, `agency`, `trama_map`, `boss`, `victory` + vozes do Mundo 0.
- **A cada mundo novo:** a trilha do mundo + as vozes dos NPCs do mundo.
- **Critério de aceite:** som funcionando no Chrome desktop e no celular Android depois do toque inicial; nenhum estalo de áudio; volume separado salvo no save.
