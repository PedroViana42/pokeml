import argparse
import csv
from collections import Counter
from pathlib import Path

import joblib
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


DATASET_PATH = Path("data/pokemon_evolution_dataset.csv")
OUTPUT_DIR = Path("outputs")

NUMERIC_FEATURES = [
    "height",
    "weight",
    "base_experience",
    "hp",
    "attack",
    "defense",
    "special_attack",
    "special_defense",
    "speed",
    "capture_rate",
]

CATEGORICAL_FEATURES = [
    "type_1",
    "type_2",
    "generation",
    "color",
    "habitat",
    "shape",
    "is_baby",
    "is_legendary",
    "is_mythical",
]

DROP_COLUMNS = {"id", "name", "evolution_stage"}
FEATURE_COLUMNS = NUMERIC_FEATURES + CATEGORICAL_FEATURES
NUMERIC_INDICES = list(range(len(NUMERIC_FEATURES)))
CATEGORICAL_INDICES = list(range(len(NUMERIC_FEATURES), len(FEATURE_COLUMNS)))


def read_dataset(path):
    with path.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    rows = [row for row in rows if row.get("evolution_stage") and row["evolution_stage"] != "desconhecido"]
    if not rows:
        raise ValueError("Dataset vazio ou sem rotulos validos.")

    y = np.array([row["evolution_stage"] for row in rows])
    x = []

    for row in rows:
        features = []
        for key in FEATURE_COLUMNS:
            value = row.get(key)
            if key in NUMERIC_FEATURES:
                features.append(float(value) if value not in ("", None) else np.nan)
            else:
                features.append(value if value not in ("", None) else "unknown")
        x.append(features)

    return np.array(x, dtype=object), y, rows


def make_preprocessor():
    numeric_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )

    categorical_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ]
    )

    return ColumnTransformer(
        transformers=[
            ("num", numeric_pipeline, NUMERIC_INDICES),
            ("cat", categorical_pipeline, CATEGORICAL_INDICES),
        ]
    )


def model_searches():
    return {
        "LogisticRegression": (
            LogisticRegression(max_iter=3000, class_weight="balanced"),
            {
                "model__C": [0.1, 1.0, 10.0],
                "model__solver": ["lbfgs"],
            },
        ),
        "RandomForestClassifier": (
            RandomForestClassifier(random_state=42, class_weight="balanced"),
            {
                "model__n_estimators": [100, 250],
                "model__max_depth": [None, 6, 10],
                "model__min_samples_leaf": [1, 2, 4],
            },
        ),
    }


def write_confusion_matrix(path, labels, matrix):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["real/predito", *labels])
        for label, row in zip(labels, matrix):
            writer.writerow([label, *row])


def class_balance_text(y):
    counts = Counter(y)
    total = len(y)
    lines = ["Distribuicao das classes:"]
    for label, count in sorted(counts.items()):
        lines.append(f"- {label}: {count} ({count / total:.1%})")
    return "\n".join(lines)


def train(dataset_path, output_dir):
    output_dir.mkdir(exist_ok=True)
    x, y, rows = read_dataset(dataset_path)
    class_counts = Counter(y)
    min_class_count = min(class_counts.values())
    cv_folds = min(5, min_class_count)

    if cv_folds < 2:
        raise ValueError("Cada classe precisa ter pelo menos 2 exemplos para validacao cruzada.")

    x_train, x_test, y_train, y_test = train_test_split(
        x,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y,
    )

    report_parts = [
        "Pipeline de Machine Learning para Classificar o Estagio Evolutivo de Pokemon",
        "=" * 74,
        f"Total de exemplos: {len(rows)}",
        class_balance_text(y),
        "",
        f"Validacao cruzada usada no GridSearchCV: {cv_folds} folds",
        "",
    ]

    best_name = None
    best_estimator = None
    best_score = -1.0

    for name, (model, grid) in model_searches().items():
        pipeline = Pipeline(
            steps=[
                ("preprocess", make_preprocessor()),
                ("model", model),
            ]
        )

        search = GridSearchCV(
            pipeline,
            param_grid=grid,
            cv=cv_folds,
            scoring="f1_macro",
            n_jobs=-1,
        )
        search.fit(x_train, y_train)
        predictions = search.predict(x_test)
        accuracy = accuracy_score(y_test, predictions)
        labels = sorted(set(y_test) | set(predictions))
        matrix = confusion_matrix(y_test, predictions, labels=labels)

        report_parts.extend(
            [
                f"Modelo: {name}",
                "-" * (8 + len(name)),
                f"Melhor f1_macro no GridSearchCV: {search.best_score_:.4f}",
                f"Acuracia no teste: {accuracy:.4f}",
                f"Melhores hiperparametros: {search.best_params_}",
                "",
                classification_report(y_test, predictions, zero_division=0),
                "",
            ]
        )

        matrix_path = output_dir / f"confusion_matrix_{name}.csv"
        write_confusion_matrix(matrix_path, labels, matrix)

        if search.best_score_ > best_score:
            best_score = search.best_score_
            best_name = name
            best_estimator = search.best_estimator_

    joblib.dump(best_estimator, output_dir / "best_pokemon_evolution_model.joblib")
    report_parts.append(f"Melhor modelo geral pelo GridSearchCV: {best_name} ({best_score:.4f})")

    report_path = output_dir / "model_results.txt"
    report_path.write_text("\n".join(report_parts), encoding="utf-8")
    print(report_path.read_text(encoding="utf-8"))
    print(f"\nModelo salvo em: {output_dir / 'best_pokemon_evolution_model.joblib'}")


def main():
    parser = argparse.ArgumentParser(description="Treina pipelines para classificar estagio evolutivo de Pokemon.")
    parser.add_argument("--dataset", type=Path, default=DATASET_PATH, help="Caminho do CSV gerado pela coleta.")
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR, help="Pasta de saida dos resultados.")
    args = parser.parse_args()

    train(args.dataset, args.output_dir)


if __name__ == "__main__":
    main()
