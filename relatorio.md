# Relatorio - Pipeline de Machine Learning para Classificar o Estagio Evolutivo de Pokemon

## Objetivo

O objetivo do projeto e construir e avaliar um pipeline completo de Machine Learning capaz de classificar o estagio evolutivo de um Pokemon a partir de atributos coletados da PokeAPI.

## Dados

Foram utilizados dados publicos da PokeAPI, incluindo atributos numericos, categoricos e informacoes de especie.

Variaveis numericas:

- altura
- peso
- experiencia base
- hp
- attack
- defense
- special attack
- special defense
- speed
- taxa de captura

Variaveis categoricas:

- tipo primario
- tipo secundario
- geracao
- cor
- habitat
- formato
- se e bebe
- se e lendario
- se e mitico

Variavel alvo:

- `evolution_stage`

Classes:

- `inicial`
- `intermediario`
- `final`
- `sem_evolucao`

## Pre-processamento

O pipeline aplica imputacao de valores ausentes, normalizacao das variaveis numericas com `StandardScaler` e codificacao das variaveis categoricas com `OneHotEncoder`.

## Modelagem

Foram comparados pelo menos dois algoritmos:

- Regressao Logistica
- Random Forest

O ajuste de hiperparametros foi realizado com `GridSearchCV`, usando `f1_macro` como metrica principal por se tratar de um problema multiclasse possivelmente desbalanceado.

## Avaliacao

As metricas utilizadas foram:

- acuracia
- precision
- recall
- f1-score
- matriz de confusao

Os resultados completos sao gerados em `outputs/model_results.txt` apos a execucao do treinamento.

Na execucao final com os 386 primeiros Pokemon, a Random Forest obteve melhor resultado geral, com acuracia de 0.7821 no conjunto de teste e `f1_macro` de 0.7279 durante o `GridSearchCV`. A Regressao Logistica obteve acuracia de 0.6923 e `f1_macro` de 0.7073 na validacao cruzada.

## Analise Critica

Espera-se que Pokemon em estagios finais tenham, em media, stats mais altos, maior experiencia base e maior peso/altura. Entretanto, existem excecoes importantes, como Pokemon sem evolucao, lendarios, miticos e linhas evolutivas com ramificacoes. Por isso, a avaliacao por classe e a matriz de confusao sao importantes para entender onde o modelo erra.
