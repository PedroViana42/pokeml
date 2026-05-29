# Pipeline de Machine Learning para Classificar o Estagio Evolutivo de Pokemon

Projeto avaliativo de Machine Learning usando dados da PokeAPI.

## Objetivo

Construir um pipeline completo para classificar Pokemon em quatro classes:

- `inicial`
- `intermediario`
- `final`
- `sem_evolucao`

## Como Rodar

Instale as dependencias:

```bash
pip install -r requirements.txt
```

Colete os dados:

```bash
python collect_pokemon_data.py --limit 151
```

Gere uma EDA textual:

```bash
python eda_pokemon_dataset.py
```

Treine e avalie os modelos:

```bash
python train_pokemon_model.py
```

## Entregaveis Gerados

- `data/pokemon_evolution_dataset.csv`: dataset final.
- `data/cache/`: cache das respostas da PokeAPI.
- `outputs/eda_summary.txt`: resumo exploratorio do dataset.
- `outputs/model_results.txt`: metricas, melhores hiperparametros e relatorio dos modelos.
- `outputs/confusion_matrix_*.csv`: matrizes de confusao.
- `outputs/best_pokemon_evolution_model.joblib`: melhor pipeline treinado.
- `docs/explicacao_projeto.md`: documento de explicacao em Markdown.
- `docs/explicacao_projeto.docx`: documento de explicacao em Word.

## Pipeline

O treinamento usa:

- `SimpleImputer` para valores ausentes.
- `StandardScaler` em variaveis numericas.
- `OneHotEncoder` em variaveis categoricas.
- `GridSearchCV` para ajuste de hiperparametros.
- Comparacao entre `LogisticRegression` e `RandomForestClassifier`.

## Fonte Dos Dados

Dados obtidos da PokeAPI:

- https://pokeapi.co/api/v2/pokemon/{id}
- https://pokeapi.co/api/v2/pokemon-species/{id}
- https://pokeapi.co/api/v2/evolution-chain/{id}
