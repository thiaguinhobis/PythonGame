# Projeto: CORREIO DA TRAMA, o jogo-curso de Python do Thiago

> **Foco atual (dez/2026):** o app principal é o **Python em 5** (pasta `python-em-5/`, publicado como artifact no claude.ai). O jogo Correio da Trama está pausado: não construa nada novo nele sem o Thiago pedir. No app, o conteúdo fica em `python-em-5/blocos/`, e o `python validar.py` mais o `node ferramentas/validar_brython.cjs` substituem o validador da seção 13.

## Documentos do projeto (leia nesta ordem)
1. **CLAUDE.md** (este): quem sou eu, objetivo, como trabalhar comigo.
2. **GAME_DESIGN.md**: o design completo do jogo (história, mecânicas, pedagogia, arquitetura técnica, fases de entrega). **Fonte principal do que construir.**
3. **CURRICULUM.md**: todas as missões, do zero absoluto ao nível profissional. **Fonte de verdade do conteúdo.**
4. **ROADMAP.md**: linha do tempo de 26 semanas juntando construção e estudo. **Marque as caixinhas e a data ao terminar cada fase.**
5. **AUDIO.md**: trilhas, efeitos sonoros e vozes "bip por letra" (complemento da seção 10 do GAME_DESIGN.md).
6. **MUNDO_PROGRAMAVEL.md**: tudo que o jogador escreve muda o jogo (personagem com o nome do jogador, objetos com métodos e atributos ao vivo, `help()`, Oficina do Pardal, habilidades e eventos), com um registro único de API (complemento do GAME_DESIGN.md).
7. **LOGICA.md**: a Oficina de Lógica (pensamento computacional, teste de mesa, fluxograma) e as fontes da pesquisa.

Se houver conflito: CURRICULUM.md manda no conteúdo e GAME_DESIGN.md manda no resto.

## Quem sou eu
- Thiago, estudante do último ano de Engenharia Agronômica (UNISO, Sorocaba/SP). Formatura prevista para agosto de 2027.
- Estagiário de Customer Success numa empresa de monitoramento inteligente de água (IoT). Atendo mais de 100 clientes, inclusive da América Latina.
- Português nativo; inglês e espanhol em nível de conversação.
- Windows (sem Mac). **Python e VS Code já instalados.**
- **Nível em Python: ZERO.** Nunca programei. O jogo precisa me ensinar tudo desde o que é um programa.

## Objetivo
- Aprender Python do zero até conseguir trabalhar com isso, principalmente em **vagas remotas em inglês** (ganhando em dólar).
- Vagas realistas: Technical Customer Success / Support Engineer, Data/Ops Analyst Jr, projetos de IA que pedem português (avaliação de código e dados).
- Metas concretas: passar na certificação **PCEP-30-03** e ter **3 projetos no GitHub** com README em inglês.

## Rotina de estudo (o jogo precisa caber nela)
- Dias de semana: 15 a 20 min nos momentos livres, **muitas vezes no celular** (Desafio do Dia).
- Fim de semana: das 12h às 14h, no PC (expedições e projetos).
- Quero aprender de forma dinâmica, sem ser chato, resolvendo exercícios e aplicando no dia a dia.

## A base pedagógica que escolhemos (já está nos documentos)
- **Vídeo "5 degraus":** prova de conceito → fundamentos → ferramentas → projetos → IA (só no fim).
- **Método 5Qs** (curso de Lógica de Programação 2.0): entrada, o que fazer, restrições, resultado, passos. Vira o "Mapa 5Qs" de toda missão.
- **Livro-base:** *Automate the Boring Stuff with Python*, 3ª ed. (grátis online). **Curso-base:** CS50P (Harvard, grátis).
- **PRIMM** (Predict, Run, Investigate, Modify, Make) em cada conceito novo, com andaime que vai sumindo e revisão espaçada.

## Como quero que você trabalhe comigo
- Respostas em português, concisas e diretas, estruturadas e com números concretos.
- Gosto de **menus de opções numeradas** para escolher o próximo passo.
- **Siga as fases de entrega da seção 14 do GAME_DESIGN.md**, uma por vez. Comece pela **F1 (motor)** e depois a **F2 (Mundo 0)**.
- Antes de dizer que uma fase está pronta: **rode o validador de conteúdo (seção 13)**, abra o jogo no navegador (desktop e tamanho de celular), jogue as missões novas do início ao fim e confira o console sem erros.
- Me mostre como testar no meu PC (comandos de PowerShell para Windows).
- Vá explicando o que está fazendo no código, mas sem me afogar: ainda sou iniciante, e ler código também é aprendizado para mim.
- Escreva o conteúdo das missões com cuidado: **nenhuma missão pode cobrar algo que ainda não foi ensinado.**
- Faça commits pequenos e frequentes (estou aprendendo Git no próprio jogo, Mundo 8).

## Primeira mensagem sugerida
"Leia o CLAUDE.md, o GAME_DESIGN.md e o CURRICULUM.md. Me dê um plano curto da Fase F1 e comece a construir."
