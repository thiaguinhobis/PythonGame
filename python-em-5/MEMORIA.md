# Como o Python em 5 faz você lembrar

O que a pesquisa sobre memória diz e o que o app faz com isso. Em uma frase: **lembrar fixa mais do que reler, e lembrar no momento certo fixa ainda mais.**

## 1. O que a ciência mostra

| Descoberta | Estudo | Número que importa |
|---|---|---|
| **Prática de recuperação**: tentar lembrar vence reler | Roediger e Karpicke (2006); Karpicke e Roediger (2008) | Depois que você já consegue lembrar, testar de novo melhora a retenção e reestudar não melhora |
| **Prática espaçada**: espalhar vence concentrar | Cepeda et al. (2008), mais de 1.350 pessoas | O melhor intervalo é de 10 a 20% do tempo que você quer lembrar. Para lembrar por 1 ano, revise a cada ~1 a 2 meses |
| As 2 técnicas de **maior utilidade** em 10 avaliadas | Dunlosky et al. (2013) | Testar-se e espaçar ganharam "alta utilidade". Grifar e reler ganharam "baixa" |
| **Reaprendizado sucessivo**: recuperar até acertar, em várias sessões | Rawson, Dunlosky e Sciartelli (2013) | Uma única sessão extra de reaprendizado aumenta muito a retenção |
| **Hipercorreção**: errar com certeza grava a correção | Butterfield e Metcalfe (2001) | Erros cometidos com alta confiança são corrigidos mais vezes depois do feedback do que os cometidos na dúvida |
| **Intercalação**: misturar tipos de problema | Brunmair e Richter (2019), meta-análise de 59 estudos | Efeito médio g = 0,42, maior quando os conceitos se parecem e se confundem |
| **Sono** consolida o que você estudou | Diekelmann e Born (2010) | A memória é reativada e estabilizada durante o sono. Saber que haverá teste aumenta esse efeito |
| **Modelo de memória por cartão** (FSRS) | Ye (2022); usado no Anki desde 2023 | Prevê a sua chance de lembrar e marca a revisão quando ela cai para 90% |

## 2. O que o app faz com isso

| No app | Base |
|---|---|
| **Prever** antes de ver a explicação (PRIMM) | recuperação; errar antes de aprender também ajuda |
| **Revisão espaçada pelo FSRS**: cada degrau tem estabilidade (dias) e dificuldade, e volta quando a sua chance de lembrar chega a 90% | Cepeda; Ye |
| **Primeira revisão sempre no dia seguinte**, depois de uma noite de sono | sono; reaprendizado sucessivo |
| **"Tenho certeza / estou em dúvida"** antes de ver a resposta. A certeza muda a próxima data (nota de 1 a 4) | metacognição; hipercorreção |
| **Errou com certeza:** destaque vermelho e explicação | hipercorreção |
| **Escreva de memória**: cartões bem guardados voltam como código para escrever do zero, não como alternativa | recuperação de verdade (lembrar, não reconhecer) |
| **O que você errou volta no fim da mesma revisão** | reaprendizado sucessivo |
| **Revisão mistura degraus**, começando pelos mais fracos | intercalação; modelo do aluno (BKT) |
| **Memória: X%** na tela inicial | média da sua chance de lembrar hoje |

## 3. Como você usa (hábitos que fazem diferença)
1. **Revisão primeiro, conteúdo novo depois.** Os 2 minutos da revisão valem mais que 2 minutos de matéria nova.
2. **Seja honesto no "tenho certeza".** Marcar certeza quando é chute bagunça as datas.
3. **No "escreva de memória", não olhe a solução antes de tentar.** O esforço é o que grava. Errar e corrigir também conta.
4. **Estude antes de uma pausa ou à noite** quando der: o sono trabalha por você.
5. **Refaça um mini-projeto antigo de memória** a cada 1 ou 2 semanas. É recuperação aplicada.

## Fontes
- Dunlosky et al. (2013), *Improving Students' Learning With Effective Learning Techniques*: https://www.aft.org/ae/fall2013/dunlosky e https://pubmed.ncbi.nlm.nih.gov/26173288/
- Cepeda et al. (2008), *Spacing effects in learning: a temporal ridgeline of optimal retention*: https://pubmed.ncbi.nlm.nih.gov/19076480/
- Roediger e Karpicke (2006); Karpicke e Roediger (2008): https://www.cmu.edu/teaching/resources/instructionalstrategies/activelearningstrategies/retrievalpractice/ e https://profiles.wustl.edu/en/publications/the-critical-importance-of-retrieval-for-learning/
- Rawson, Dunlosky e Sciartelli (2013), *The Power of Successive Relearning*: https://www.retrievalpractice.org/archive/2018/successive-relearning
- Butterfield e Metcalfe (2001), hipercorreção: https://pmc.ncbi.nlm.nih.gov/articles/PMC3079415
- Brunmair e Richter (2019), meta-análise de intercalação: https://pubmed.ncbi.nlm.nih.gov/31556629/
- Sono e consolidação: https://pmc.ncbi.nlm.nih.gov/articles/PMC5959224 e https://link.springer.com/article/10.3758/s13423-024-02489-1
- FSRS (fórmulas e pesos padrão do FSRS-5): https://borretti.me/article/implementing-fsrs-in-100-lines, https://expertium.github.io/Algorithm.html e https://faqs.ankiweb.net/what-spaced-repetition-algorithm
