# Projeto ML: "Como eu aprendo Python" (portfólio)

Um projeto de Machine Learning com **os seus próprios dados de estudo**. O app Python em 5 registra cada tentativa, e aqui você treina um modelo que prevê se vai acertar a próxima pergunta de um conceito. Depois compara esse modelo com o que o app usa hoje.

**Quando fazer:** depois das missões W7-11 (pandas) e W8-02 (pip e venv) do jogo e com pelo menos **500 eventos** no CSV (cerca de 6 semanas de uso). Com menos que isso, o resultado é ruído.

**Por que vale para o portfólio:** é um problema real de EdTech (knowledge tracing), feito com dados reais, um baseline, separação por tempo e uma métrica certa. É exatamente o tipo de raciocínio que vagas de Data/Ops Analyst e avaliação de IA pedem. README em inglês.

---

## 1. Os dados

No app: **Seu aprendizado → Exportar dados (CSV)**. Cada linha é um evento:

| coluna | o que é |
|---|---|
| `data_hora` | quando aconteceu (UTC) |
| `degrau` | conceito (ex.: `2.3`), ou `p1`/`p2` nos projetos |
| `bloco` | bloco do degrau |
| `tipo` | `prever`, `investigar`, `exercicio`, `desafio`, `reforco`, `revisao`, `aquecimento`, `teste`, `projeto` |
| `acertou` | 1 ou 0 (**o alvo**) |
| `tentativas` | número da tentativa no exercício |
| `dicas` | dicas vistas antes da tentativa |
| `viu_solucao` | 1 se viu a solução |
| `erro` | tipo do erro (`SyntaxError`, `Saida`…) |
| `segundos` | tempo desde que o passo apareceu |

## 2. O problema (Mapa 5Qs)

1. **Entrada:** o histórico de eventos até agora.
2. **O que fazer:** estimar a chance de acertar o próximo evento de um conceito.
3. **Restrições:** só pode usar o passado de cada linha (nada do futuro).
4. **Resultado:** uma probabilidade por evento; métrica **AUC** e **log-loss**.
5. **Passos:** as etapas abaixo.

## 3. Etapas

1. **Diagnóstico** (pandas): quantos eventos por tipo e por degrau, taxa de acerto geral, dias com estudo. Os acertos estão desbalanceados? Anote os números.
2. **Separação por tempo:** os primeiros 80% dos eventos (por `data_hora`) são o treino e os 20% finais são o teste. **Nunca embaralhe:** no teste, o modelo estaria "vendo o futuro".
3. **Baseline:** a taxa de acerto de cada degrau **no treino** vira a previsão no teste. Meça AUC e log-loss. É o piso que o resto precisa bater.
4. **BKT (o mesmo modelo do app):**
   ```powershell
   pip install pyBKT pandas scikit-learn
   ```
   Renomeie as colunas para o formato do pyBKT (`user_id`, `skill_name`, `correct`, `order_id`), treine com `model.fit(...)` no treino e avalie com `model.evaluate(..., metric="auc")` no teste.
5. **Compare com o app:** os parâmetros fixos do app estão na tabela abaixo. Os que o pyBKT aprendeu dos seus dados são parecidos? Qual tem AUC melhor no teste?
6. **Modelo com mais informação (opcional):** LightGBM com features calculadas **só com o passado** de cada linha: acertos anteriores no degrau, dicas, tempo, dias desde a última vez. Bate o BKT?
7. **Análise de erro:** em que degraus e tipos o modelo mais erra? O que isso diz sobre o seu aprendizado?
8. **Fechamento:** README em inglês com o problema, os dados, uma tabela de métricas (baseline × BKT × LightGBM) e 3 aprendizados.

## 4. Parâmetros que o app usa hoje

| parâmetro | valor | significado |
|---|---|---|
| P(L0) | 0.10 | chance de já saber antes de começar |
| P(T) | 0.15 | chance de aprender a cada oportunidade |
| P(S) deslize | 0.10 | sabia, mas errou |
| P(G) chute | 0.25 múltipla escolha · 0.05 código de primeira · 0.50 código com ajuda ou reforço | não sabia, mas acertou |
| firme | ≥ 0.95 | sai da lista de atenção |
| fraco | < 0.60 | entra na revisão extra e no aquecimento |

Ver a solução conta como erro. Regra de segurança: **chute + deslize < 1**. Sem isso, o modelo pode "aprender" que errar é sinal de saber.

## 5. Armadilhas

- **Vazamento de dados:** qualquer feature que use eventos do mesmo dia ou de depois da linha.
- **Poucos dados por degrau:** junte degraus por bloco se algum tiver menos de 15 eventos.
- **Um aluno só:** o resultado vale para você e não generaliza. Diga isso no README, porque essa honestidade conta pontos.

## Fontes

- Bayesian Knowledge Tracing: Corbett & Anderson (1995); resumo em https://doi.org/10.3390/psych5030050
- pyBKT (biblioteca): https://github.com/CAHLR/pyBKT · artigo https://arxiv.org/abs/2105.00385
- Parâmetros degenerados (por que chute + deslize < 1): https://learninganalytics.upenn.edu/ryanbaker/paper_143.pdf
