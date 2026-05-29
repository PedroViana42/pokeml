import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path


DATASET_PATH = Path("data/pokemon_evolution_dataset.csv")
OUTPUT_DIR = Path("outputs")

NUMERIC_COLUMNS = [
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


def read_rows(path):
    with path.open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def mean(values):
    clean = [float(value) for value in values if value not in ("", None)]
    return sum(clean) / len(clean) if clean else 0.0


def missing_counts(rows):
    columns = rows[0].keys()
    return {
        column: sum(1 for row in rows if row.get(column) in ("", None, "unknown"))
        for column in columns
    }


def grouped_numeric_means(rows):
    grouped = defaultdict(list)
    for row in rows:
        grouped[row["evolution_stage"]].append(row)

    lines = ["Medias numericas por classe:"]
    for stage, stage_rows in sorted(grouped.items()):
        lines.append(f"\n{stage}")
        for column in NUMERIC_COLUMNS:
            values = [row[column] for row in stage_rows]
            lines.append(f"- {column}: {mean(values):.2f}")
    return "\n".join(lines)


def top_types_by_stage(rows):
    grouped = defaultdict(Counter)
    for row in rows:
        grouped[row["evolution_stage"]][row["type_1"]] += 1

    lines = ["Tipos primarios mais comuns por classe:"]
    for stage, counts in sorted(grouped.items()):
        top = ", ".join(f"{name} ({count})" for name, count in counts.most_common(5))
        lines.append(f"- {stage}: {top}")
    return "\n".join(lines)


def build_summary(rows):
    stage_counts = Counter(row["evolution_stage"] for row in rows)
    missing = missing_counts(rows)

    lines = [
        "EDA - Pokemon Evolution Dataset",
        "=" * 31,
        f"Total de linhas: {len(rows)}",
        "",
        "Distribuicao da variavel alvo:",
    ]
    total = len(rows)
    for stage, count in sorted(stage_counts.items()):
        lines.append(f"- {stage}: {count} ({count / total:.1%})")

    lines.extend(["", "Valores ausentes/unknown:"])
    for column, count in missing.items():
        if count:
            lines.append(f"- {column}: {count}")

    lines.extend(["", grouped_numeric_means(rows), "", top_types_by_stage(rows)])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Gera uma EDA textual simples do dataset de Pokemon.")
    parser.add_argument("--dataset", type=Path, default=DATASET_PATH)
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR)
    args = parser.parse_args()

    rows = read_rows(args.dataset)
    args.output_dir.mkdir(exist_ok=True)
    summary = build_summary(rows)
    output_path = args.output_dir / "eda_summary.txt"
    output_path.write_text(summary, encoding="utf-8")
    print(summary)
    print(f"\nResumo salvo em: {output_path}")


if __name__ == "__main__":
    main()
