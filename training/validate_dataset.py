#!/usr/bin/env python3
"""
Script para validar que todos los SQLs del dataset son ejecutables.
Conecta a la BD TechStore y verifica cada consulta.
"""

import json
import os
import sys
from pathlib import Path
from typing import List, Dict, Tuple
import psycopg2
from psycopg2 import sql, Error

# Configuración
RAW_DIR = Path(__file__).parent / "data" / "raw"
RESULTS_DIR = Path(__file__).parent / "results"

# Configuración de BD desde variables de entorno
DB_CONFIG = {
    "host": os.getenv("POSTGRES_HOST", "localhost"),
    "port": os.getenv("POSTGRES_PORT", "5434"),
    "database": os.getenv("POSTGRES_DB", "techstore"),
    "user": os.getenv("POSTGRES_USER", "techstore"),
    "password": os.getenv("POSTGRES_PASSWORD", "techstore123")
}


def connect_db():
    """Conecta a la base de datos PostgreSQL."""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        conn.set_session(readonly=True, autocommit=True)
        return conn
    except Error as e:
        print(f"✗ Error conectando a BD: {e}")
        sys.exit(1)


def load_all_examples() -> List[Dict]:
    """Carga todos los ejemplos de los archivos raw."""
    all_examples = []

    raw_files = list(RAW_DIR.glob("*.json"))

    for filepath in raw_files:
        with open(filepath, "r", encoding="utf-8") as f:
            examples = json.load(f)
            for ex in examples:
                ex["source_file"] = filepath.name
            all_examples.extend(examples)

    return all_examples


def validate_sql(cursor, sql_query: str) -> Tuple[bool, str]:
    """
    Valida un SQL ejecutándolo con EXPLAIN (no ejecuta realmente).
    Retorna (success, error_message).
    """
    try:
        # Usar EXPLAIN para validar sin ejecutar
        cursor.execute(f"EXPLAIN {sql_query}")
        return True, ""
    except Error as e:
        return False, str(e)


def validate_sql_execute(cursor, sql_query: str) -> Tuple[bool, str, int]:
    """
    Valida un SQL ejecutándolo realmente (con LIMIT para seguridad).
    Retorna (success, error_message, row_count).
    """
    try:
        # Agregar LIMIT si no tiene para evitar resultados enormes
        test_query = sql_query.rstrip(";")
        if "LIMIT" not in test_query.upper():
            test_query = f"SELECT * FROM ({test_query}) subq LIMIT 5"

        cursor.execute(test_query)
        rows = cursor.fetchall()
        return True, "", len(rows)
    except Error as e:
        return False, str(e), 0


def save_results(valid: List[Dict], invalid: List[Dict]) -> None:
    """Guarda los resultados de validación."""
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    # Guardar errores
    errors_path = RESULTS_DIR / "validation_errors.json"
    with open(errors_path, "w", encoding="utf-8") as f:
        json.dump(invalid, f, ensure_ascii=False, indent=2)

    # Guardar métricas
    metrics = {
        "total": len(valid) + len(invalid),
        "valid": len(valid),
        "invalid": len(invalid),
        "success_rate": len(valid) / (len(valid) + len(invalid)) * 100 if valid or invalid else 0,
        "errors_by_file": {}
    }

    for item in invalid:
        source = item.get("source_file", "unknown")
        metrics["errors_by_file"][source] = metrics["errors_by_file"].get(source, 0) + 1

    metrics_path = RESULTS_DIR / "validation_metrics.json"
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(metrics, f, ensure_ascii=False, indent=2)

    print(f"\n✓ Resultados guardados en {RESULTS_DIR}")


def main():
    print("="*60)
    print("VALIDACIÓN DE SQL DEL DATASET")
    print("="*60 + "\n")

    # 1. Conectar a BD
    print(f"Conectando a BD: {DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}")
    conn = connect_db()
    cursor = conn.cursor()
    print("✓ Conectado exitosamente\n")

    # 2. Cargar ejemplos
    print("Cargando ejemplos...")
    examples = load_all_examples()
    print(f"✓ Cargados {len(examples)} ejemplos\n")

    # 3. Validar cada SQL
    print("Validando SQLs...")
    valid = []
    invalid = []

    for i, ex in enumerate(examples, 1):
        sql_query = ex["output"]

        # Usar EXPLAIN para validación rápida
        success, error = validate_sql(cursor, sql_query)

        if success:
            valid.append(ex)
            status = "✓"
        else:
            invalid.append({
                **ex,
                "error": error
            })
            status = "✗"

        # Progreso cada 100
        if i % 100 == 0 or i == len(examples):
            print(f"  Progreso: {i}/{len(examples)} - Válidos: {len(valid)}, Inválidos: {len(invalid)}")

    # 4. Resultados
    print("\n" + "="*60)
    print("RESULTADOS DE VALIDACIÓN")
    print("="*60)
    print(f"Total ejemplos: {len(examples)}")
    print(f"Válidos: {len(valid)} ({len(valid)/len(examples)*100:.1f}%)")
    print(f"Inválidos: {len(invalid)} ({len(invalid)/len(examples)*100:.1f}%)")

    if invalid:
        print("\nErrores por archivo:")
        errors_by_file = {}
        for item in invalid:
            source = item.get("source_file", "unknown")
            errors_by_file[source] = errors_by_file.get(source, 0) + 1

        for file, count in sorted(errors_by_file.items()):
            print(f"  - {file}: {count} errores")

        print("\nPrimeros 5 errores:")
        for item in invalid[:5]:
            print(f"\n  Archivo: {item.get('source_file')}")
            print(f"  Pregunta: {item['input'][:60]}...")
            print(f"  SQL: {item['output'][:80]}...")
            print(f"  Error: {item['error'][:100]}...")

    # 5. Guardar resultados
    save_results(valid, invalid)

    # 6. Cerrar conexión
    cursor.close()
    conn.close()

    # Retornar código de salida basado en resultados
    if len(invalid) > 0:
        print(f"\n⚠ Hay {len(invalid)} SQLs inválidos que necesitan corrección")
        sys.exit(1)
    else:
        print("\n✓ Todos los SQLs son válidos!")
        sys.exit(0)


if __name__ == "__main__":
    main()
