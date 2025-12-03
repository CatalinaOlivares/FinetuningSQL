#!/usr/bin/env python3
"""
Script para preparar el dataset de entrenamiento.
Combina todos los archivos JSON raw y los divide en train/val/test.
"""

import json
import random
from pathlib import Path
from typing import List, Dict

# Configuración
RAW_DIR = Path(__file__).parent / "data" / "raw"
PROCESSED_DIR = Path(__file__).parent / "data" / "processed"
TRAIN_RATIO = 0.8
VAL_RATIO = 0.1
TEST_RATIO = 0.1
RANDOM_SEED = 42


def load_raw_data() -> List[Dict]:
    """Carga todos los archivos JSON del directorio raw."""
    all_examples = []

    raw_files = [
        "select_basic.json",
        "where_filters.json",
        "aggregations.json",
        "joins.json",
        "group_by.json",
        "complex.json"
    ]

    for filename in raw_files:
        filepath = RAW_DIR / filename
        if filepath.exists():
            with open(filepath, "r", encoding="utf-8") as f:
                examples = json.load(f)
                # Agregar metadata de origen
                for ex in examples:
                    ex["source"] = filename.replace(".json", "")
                all_examples.extend(examples)
                print(f"✓ Cargados {len(examples)} ejemplos de {filename}")
        else:
            print(f"✗ No encontrado: {filename}")

    return all_examples


def shuffle_and_split(data: List[Dict]) -> tuple:
    """Mezcla los datos y los divide en train/val/test."""
    random.seed(RANDOM_SEED)
    random.shuffle(data)

    total = len(data)
    train_end = int(total * TRAIN_RATIO)
    val_end = train_end + int(total * VAL_RATIO)

    train_data = data[:train_end]
    val_data = data[train_end:val_end]
    test_data = data[val_end:]

    return train_data, val_data, test_data


def format_for_training(examples: List[Dict]) -> List[Dict]:
    """
    Formatea los ejemplos para el formato de entrenamiento de Unsloth/Llama.
    Elimina metadata y asegura formato consistente.
    """
    formatted = []
    for ex in examples:
        formatted.append({
            "instruction": ex["instruction"],
            "input": ex["input"],
            "output": ex["output"]
        })
    return formatted


def save_dataset(data: List[Dict], filename: str) -> None:
    """Guarda el dataset en formato JSON."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    filepath = PROCESSED_DIR / filename

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"✓ Guardado {filename}: {len(data)} ejemplos")


def print_statistics(train: List, val: List, test: List, raw: List) -> None:
    """Imprime estadísticas del dataset."""
    print("\n" + "="*50)
    print("ESTADÍSTICAS DEL DATASET")
    print("="*50)
    print(f"Total ejemplos: {len(raw)}")
    print(f"  - Train: {len(train)} ({len(train)/len(raw)*100:.1f}%)")
    print(f"  - Validation: {len(val)} ({len(val)/len(raw)*100:.1f}%)")
    print(f"  - Test: {len(test)} ({len(test)/len(raw)*100:.1f}%)")

    # Estadísticas por categoría
    print("\nDistribución por categoría:")
    categories = {}
    for ex in raw:
        cat = ex.get("source", "unknown")
        categories[cat] = categories.get(cat, 0) + 1

    for cat, count in sorted(categories.items()):
        print(f"  - {cat}: {count} ejemplos")


def main():
    print("="*50)
    print("PREPARACIÓN DEL DATASET DE ENTRENAMIENTO")
    print("="*50 + "\n")

    # 1. Cargar datos raw
    print("Cargando datos raw...")
    raw_data = load_raw_data()

    if not raw_data:
        print("✗ No se encontraron datos. Abortando.")
        return

    # 2. Dividir en train/val/test
    print("\nDividiendo dataset...")
    train_data, val_data, test_data = shuffle_and_split(raw_data)

    # 3. Formatear para entrenamiento
    train_formatted = format_for_training(train_data)
    val_formatted = format_for_training(val_data)
    test_formatted = format_for_training(test_data)

    # 4. Guardar
    print("\nGuardando datasets procesados...")
    save_dataset(train_formatted, "train.json")
    save_dataset(val_formatted, "val.json")
    save_dataset(test_formatted, "test.json")

    # 5. Estadísticas
    print_statistics(train_data, val_data, test_data, raw_data)

    print("\n✓ Dataset preparado exitosamente!")
    print(f"  Archivos en: {PROCESSED_DIR}")


if __name__ == "__main__":
    main()
