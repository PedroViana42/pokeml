import argparse
import csv
import json
import time
from pathlib import Path
from urllib.parse import urlparse

import requests


API_BASE = "https://pokeapi.co/api/v2"
DATA_DIR = Path("data")
CACHE_DIR = DATA_DIR / "cache"
OUTPUT_PATH = DATA_DIR / "pokemon_evolution_dataset.csv"


FIELDNAMES = [
    "id",
    "name",
    "height",
    "weight",
    "base_experience",
    "hp",
    "attack",
    "defense",
    "special_attack",
    "special_defense",
    "speed",
    "type_1",
    "type_2",
    "generation",
    "capture_rate",
    "color",
    "habitat",
    "shape",
    "is_baby",
    "is_legendary",
    "is_mythical",
    "evolution_stage",
]


def cache_name(url):
    parsed = urlparse(url)
    safe_path = parsed.path.strip("/").replace("/", "__")
    return CACHE_DIR / f"{safe_path}.json"


def get_json(url, delay=0.05):
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    path = cache_name(url)
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))

    response = requests.get(url, timeout=30)
    response.raise_for_status()
    data = response.json()
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    time.sleep(delay)
    return data


def evolution_chain_id(species_data):
    url = species_data["evolution_chain"]["url"]
    return int(url.rstrip("/").split("/")[-1])


def walk_chain(node, depth=0, result=None):
    if result is None:
        result = {}

    species_name = node["species"]["name"]
    result[species_name] = depth
    for child in node.get("evolves_to", []):
        walk_chain(child, depth + 1, result)
    return result


def classify_stage(species_name, chain_data):
    depths = walk_chain(chain_data["chain"])

    if len(depths) == 1:
        return "sem_evolucao"

    depth = depths.get(species_name)
    max_depth = max(depths.values())

    if depth is None:
        return "desconhecido"
    if depth == 0:
        return "inicial"
    if depth == max_depth:
        return "final"
    return "intermediario"


def stat_map(pokemon_data):
    names = {
        "hp": "hp",
        "attack": "attack",
        "defense": "defense",
        "special-attack": "special_attack",
        "special-defense": "special_defense",
        "speed": "speed",
    }
    stats = {value: "" for value in names.values()}
    for item in pokemon_data["stats"]:
        source_name = item["stat"]["name"]
        if source_name in names:
            stats[names[source_name]] = item["base_stat"]
    return stats


def pokemon_types(pokemon_data):
    ordered = sorted(pokemon_data["types"], key=lambda item: item["slot"])
    names = [item["type"]["name"] for item in ordered]
    return names[0] if names else "", names[1] if len(names) > 1 else "none"


def build_row(pokemon_id):
    pokemon = get_json(f"{API_BASE}/pokemon/{pokemon_id}")
    species = get_json(f"{API_BASE}/pokemon-species/{pokemon_id}")
    chain = get_json(species["evolution_chain"]["url"])

    stats = stat_map(pokemon)
    type_1, type_2 = pokemon_types(pokemon)
    species_name = species["name"]

    return {
        "id": pokemon["id"],
        "name": pokemon["name"],
        "height": pokemon.get("height", ""),
        "weight": pokemon.get("weight", ""),
        "base_experience": pokemon.get("base_experience") or "",
        "hp": stats["hp"],
        "attack": stats["attack"],
        "defense": stats["defense"],
        "special_attack": stats["special_attack"],
        "special_defense": stats["special_defense"],
        "speed": stats["speed"],
        "type_1": type_1,
        "type_2": type_2,
        "generation": species["generation"]["name"] if species.get("generation") else "",
        "capture_rate": species.get("capture_rate") or "",
        "color": species["color"]["name"] if species.get("color") else "",
        "habitat": species["habitat"]["name"] if species.get("habitat") else "unknown",
        "shape": species["shape"]["name"] if species.get("shape") else "unknown",
        "is_baby": int(bool(species.get("is_baby"))),
        "is_legendary": int(bool(species.get("is_legendary"))),
        "is_mythical": int(bool(species.get("is_mythical"))),
        "evolution_stage": classify_stage(species_name, chain),
    }


def read_existing_rows(output_path):
    if not output_path.exists():
        return {}

    with output_path.open(newline="", encoding="utf-8") as file:
        return {int(row["id"]): row for row in csv.DictReader(file) if row.get("id")}


def write_rows(output_path, rows):
    with output_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)


def collect(start_id, limit, output_path):
    DATA_DIR.mkdir(exist_ok=True)
    existing = read_existing_rows(output_path)
    rows_by_id = dict(existing)
    end_id = start_id + limit - 1

    for pokemon_id in range(start_id, end_id + 1):
        if pokemon_id in rows_by_id:
            print(f"[cache-csv] {pokemon_id}: {rows_by_id[pokemon_id]['name']}", flush=True)
            continue

        try:
            row = build_row(pokemon_id)
            rows_by_id[pokemon_id] = row
            write_rows(output_path, [rows_by_id[key] for key in sorted(rows_by_id)])
            print(f"[ok] {pokemon_id}: {row['name']} -> {row['evolution_stage']}", flush=True)
        except requests.HTTPError as exc:
            print(f"[skip] {pokemon_id}: HTTP error {exc}", flush=True)
        except Exception as exc:
            print(f"[skip] {pokemon_id}: {type(exc).__name__}: {exc}", flush=True)

    print(f"\nDataset salvo em: {output_path}")
    print(f"Linhas coletadas: {len(rows_by_id)}")


def main():
    parser = argparse.ArgumentParser(description="Coleta dados da PokeAPI para classificacao de estagio evolutivo.")
    parser.add_argument("--start-id", type=int, default=1, help="ID inicial do Pokemon.")
    parser.add_argument("--limit", type=int, default=386, help="Quantidade de Pokemon para coletar.")
    parser.add_argument("--output", type=Path, default=OUTPUT_PATH, help="Caminho do CSV de saida.")
    args = parser.parse_args()

    collect(args.start_id, args.limit, args.output)


if __name__ == "__main__":
    main()
