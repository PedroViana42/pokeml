# Pipeline de Machine Learning para Classificar o Estagio Evolutivo de Pokemon

## 1. Resumo do Projeto

Este projeto constrói um pipeline completo de Machine Learning para classificar o estágio evolutivo de Pokémon usando dados públicos da PokeAPI. O problema foi tratado como uma tarefa de classificação multiclasse, com quatro possíveis classes: `inicial`, `intermediario`, `final` e `sem_evolucao`.

O trabalho segue as etapas solicitadas na atividade avaliativa: coleta de dados, análise exploratória, pré-processamento, modelagem, ajuste de hiperparâmetros, avaliação dos modelos e análise crítica dos resultados.

## 2. Objetivo

O objetivo principal é treinar modelos capazes de prever o estágio evolutivo de um Pokémon com base em características numéricas e categóricas, como atributos de batalha, tipo, geração, altura, peso, experiência base e taxa de captura.

## 3. Fonte dos Dados

Os dados foram obtidos por meio da PokeAPI, uma API pública sobre o universo Pokémon.

Endpoints utilizados:

- `https://pokeapi.co/api/v2/pokemon/{id}`
- `https://pokeapi.co/api/v2/pokemon-species/{id}`
- `https://pokeapi.co/api/v2/evolution-chain/{id}`

Foram coletados os 386 primeiros Pokémon, correspondentes às três primeiras gerações. O script de coleta também cria um cache local das respostas da API, evitando chamadas repetidas e permitindo retomar a coleta caso ocorra algum erro de conexão.

## 4. Variáveis Utilizadas

### Variáveis numéricas

- `height`
- `weight`
- `base_experience`
- `hp`
- `attack`
- `defense`
- `special_attack`
- `special_defense`
- `speed`
- `capture_rate`

### Variáveis categóricas

- `type_1`
- `type_2`
- `generation`
- `color`
- `habitat`
- `shape`
- `is_baby`
- `is_legendary`
- `is_mythical`

### Variável alvo

A variável alvo é `evolution_stage`, criada a partir da cadeia evolutiva de cada Pokémon.

Classes:

- `inicial`: primeiro estágio de uma cadeia evolutiva.
- `intermediario`: estágio entre o inicial e o final.
- `final`: último estágio da cadeia evolutiva.
- `sem_evolucao`: Pokémon que não possui evolução.

## 5. Análise Exploratória dos Dados

O dataset final possui 386 linhas.

Distribuição da variável alvo:

| Classe | Quantidade | Percentual |
|---|---:|---:|
| final | 134 | 34,7% |
| inicial | 143 | 37,0% |
| intermediario | 57 | 14,8% |
| sem_evolucao | 52 | 13,5% |

Médias observadas por classe:

| Classe | Altura média | Peso médio | Experiência base média | Taxa de captura média |
|---|---:|---:|---:|---:|
| final | 16,20 | 793,04 | 188,67 | 60,57 |
| inicial | 7,16 | 206,50 | 63,71 | 168,45 |
| intermediario | 10,47 | 388,30 | 140,19 | 89,88 |
| sem_evolucao | 16,06 | 983,02 | 201,71 | 61,52 |

A análise mostra um padrão coerente: Pokémon iniciais tendem a ter menor experiência base, menor peso e maior taxa de captura. Pokémon finais e sem evolução tendem a apresentar atributos mais altos, o que pode ajudar o modelo a diferenciar as classes.

## 6. Pré-processamento

O pré-processamento foi feito com `ColumnTransformer` e `Pipeline`, seguindo boas práticas do scikit-learn.

Nas variáveis numéricas, foram aplicados:

- `SimpleImputer` com mediana para tratar valores ausentes.
- `StandardScaler` para normalização.

Nas variáveis categóricas, foram aplicados:

- `SimpleImputer` com valor mais frequente.
- `OneHotEncoder` para transformar categorias em variáveis numéricas.

Esse fluxo evita vazamento de dados, pois as transformações são ajustadas apenas no conjunto de treino durante a validação cruzada.

## 7. Modelagem

Foram comparados dois algoritmos:

- `LogisticRegression`
- `RandomForestClassifier`

O ajuste de hiperparâmetros foi feito com `GridSearchCV`, utilizando `f1_macro` como métrica principal. Essa métrica é adequada porque o problema é multiclasse e possui certo desbalanceamento entre as classes.

## 8. Resultados

O conjunto foi dividido em treino e teste, usando 20% dos dados para teste e estratificação pela variável alvo.

| Modelo | Melhor f1_macro no GridSearchCV | Acurácia no teste | Melhores hiperparâmetros |
|---|---:|---:|---|
| LogisticRegression | 0,7073 | 0,6923 | `C=10.0`, `solver=lbfgs` |
| RandomForestClassifier | 0,7279 | 0,7821 | `max_depth=None`, `min_samples_leaf=2`, `n_estimators=100` |

O melhor modelo geral foi o `RandomForestClassifier`, pois apresentou maior `f1_macro` na validação cruzada e maior acurácia no conjunto de teste.

Resumo do desempenho da Random Forest no teste:

| Classe | Precision | Recall | F1-score |
|---|---:|---:|---:|
| final | 0,68 | 0,93 | 0,78 |
| inicial | 0,93 | 0,97 | 0,95 |
| intermediario | 0,67 | 0,33 | 0,44 |
| sem_evolucao | 0,80 | 0,40 | 0,53 |

## 9. Análise Crítica

O modelo teve desempenho muito bom para identificar Pokémon iniciais, provavelmente porque essa classe apresenta características bem marcantes: menor experiência base, menores atributos médios e maior taxa de captura.

A classe `final` também teve bom recall, indicando que o modelo conseguiu reconhecer a maioria dos Pokémon finais. No entanto, as classes `intermediario` e `sem_evolucao` foram mais difíceis. Isso acontece porque:

- Há menos exemplos dessas classes.
- Alguns Pokémon sem evolução são fortes como Pokémon finais.
- Algumas linhas evolutivas possuem ramificações.
- Pokémon bebês ou evoluções adicionadas em gerações posteriores podem alterar a posição evolutiva de Pokémon antigos.

Essas dificuldades mostram que o problema não é trivial e justificam o uso de métricas por classe, além da acurácia geral.

## 10. Conclusão

O projeto cumpriu o objetivo de construir um pipeline completo de Machine Learning, incluindo coleta de dados, análise exploratória, pré-processamento, modelagem, ajuste de hiperparâmetros e avaliação.

Entre os modelos testados, o `RandomForestClassifier` apresentou o melhor desempenho geral, com acurácia de 0,7821 no conjunto de teste e `f1_macro` de 0,7279 na validação cruzada. Os resultados indicam que atributos como experiência base, taxa de captura, stats, altura e peso são úteis para estimar o estágio evolutivo de um Pokémon.

Como melhoria futura, seria possível coletar todas as gerações disponíveis, testar novos algoritmos, criar gráficos para visualização dos resultados e analisar a importância das variáveis no modelo Random Forest.

## 11. Como Executar o Projeto

Instalar dependências:

```bash
pip install -r requirements.txt
```

Coletar os dados:

```bash
python collect_pokemon_data.py --limit 386
```

Gerar análise exploratória:

```bash
python eda_pokemon_dataset.py
```

Treinar e avaliar os modelos:

```bash
python train_pokemon_model.py
```

## 12. Arquivos Gerados

- `data/pokemon_evolution_dataset.csv`: dataset final.
- `outputs/eda_summary.txt`: resumo da análise exploratória.
- `outputs/model_results.txt`: resultados dos modelos.
- `outputs/confusion_matrix_LogisticRegression.csv`: matriz de confusão da regressão logística.
- `outputs/confusion_matrix_RandomForestClassifier.csv`: matriz de confusão da Random Forest.
- `outputs/best_pokemon_evolution_model.joblib`: melhor modelo treinado.
