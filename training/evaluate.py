#!/usr/bin/env python3
"""
Script de evaluación del modelo fine-tuned.
Ejecutar después de entrenar para medir métricas de rendimiento.

Uso:
    python evaluate.py --model_path ./techstore_sql_model --test_file data/processed/test.json
"""

import argparse
import json
import re
import time
from pathlib import Path
from typing import Dict, List, Tuple
from dataclasses import dataclass, asdict


@dataclass
class EvaluationResult:
    """Resultado de una evaluación individual."""
    question: str
    expected_sql: str
    generated_sql: str
    is_exact_match: bool
    is_semantic_match: bool  # SQL diferente pero equivalente
    latency_ms: float
    error: str = ""


@dataclass
class EvaluationMetrics:
    """Métricas agregadas de evaluación."""
    total_examples: int
    exact_match_count: int
    exact_match_accuracy: float
    semantic_match_count: int
    semantic_match_accuracy: float
    avg_latency_ms: float
    min_latency_ms: float
    max_latency_ms: float
    error_count: int
    error_rate: float


def normalize_sql(sql: str) -> str:
    """Normaliza SQL para comparación."""
    if not sql:
        return ""

    # Convertir a minúsculas
    sql = sql.lower()

    # Remover comentarios
    sql = re.sub(r'--.*$', '', sql, flags=re.MULTILINE)
    sql = re.sub(r'/\*.*?\*/', '', sql, flags=re.DOTALL)

    # Normalizar espacios
    sql = re.sub(r'\s+', ' ', sql).strip()

    # Remover punto y coma final
    sql = sql.rstrip(';')

    # Normalizar comillas
    sql = sql.replace('"', "'")

    return sql


def check_semantic_equivalence(sql1: str, sql2: str) -> bool:
    """
    Verifica si dos SQLs son semánticamente equivalentes.
    Esta es una versión simplificada - para una versión completa
    se necesitaría ejecutar ambos y comparar resultados.
    """
    norm1 = normalize_sql(sql1)
    norm2 = normalize_sql(sql2)

    if norm1 == norm2:
        return True

    # Verificar patrones comunes de equivalencia
    # COUNT(*) vs COUNT(1)
    if norm1.replace('count(*)', 'count(1)') == norm2:
        return True
    if norm1.replace('count(1)', 'count(*)') == norm2:
        return True

    # AS opcional en alias
    norm1_no_as = re.sub(r'\s+as\s+', ' ', norm1)
    norm2_no_as = re.sub(r'\s+as\s+', ' ', norm2)
    if norm1_no_as == norm2_no_as:
        return True

    return False


def load_test_data(test_file: str) -> List[Dict]:
    """Carga el dataset de test."""
    with open(test_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def evaluate_with_model(model, tokenizer, test_data: List[Dict], schema: str) -> Tuple[List[EvaluationResult], EvaluationMetrics]:
    """
    Evalúa el modelo con el dataset de test.

    Args:
        model: Modelo cargado
        tokenizer: Tokenizer del modelo
        test_data: Lista de ejemplos de test
        schema: Schema de la BD para el prompt

    Returns:
        Tuple de (resultados individuales, métricas agregadas)
    """
    results = []
    latencies = []

    PROMPT_TEMPLATE = """<|begin_of_text|><|start_header_id|>system<|end_header_id|>

Eres un experto en SQL. Tu tarea es convertir preguntas en español a consultas SQL válidas.

{schema}

REGLAS:
- Solo genera consultas SELECT (nunca DROP, DELETE, UPDATE, INSERT)
- Usa los nombres exactos de tablas y columnas del schema
- Responde SOLO con el SQL, sin explicaciones adicionales<|eot_id|><|start_header_id|>user<|end_header_id|>

{input}<|eot_id|><|start_header_id|>assistant<|end_header_id|>

"""

    for i, example in enumerate(test_data):
        question = example['input']
        expected = example['output']

        # Generar SQL
        prompt = PROMPT_TEMPLATE.format(schema=schema, input=question)

        try:
            import torch

            start_time = time.time()

            inputs = tokenizer(prompt, return_tensors="pt").to("cuda")

            with torch.no_grad():
                outputs = model.generate(
                    **inputs,
                    max_new_tokens=256,
                    temperature=0.1,
                    do_sample=True,
                    pad_token_id=tokenizer.eos_token_id,
                )

            latency_ms = (time.time() - start_time) * 1000

            response = tokenizer.decode(outputs[0], skip_special_tokens=True)
            generated = response.split("assistant")[-1].strip()
            generated = generated.replace("<|eot_id|>", "").strip()

            error = ""

        except Exception as e:
            generated = ""
            latency_ms = 0
            error = str(e)

        # Evaluar
        is_exact = normalize_sql(generated) == normalize_sql(expected)
        is_semantic = check_semantic_equivalence(generated, expected)

        result = EvaluationResult(
            question=question,
            expected_sql=expected,
            generated_sql=generated,
            is_exact_match=is_exact,
            is_semantic_match=is_semantic,
            latency_ms=latency_ms,
            error=error
        )

        results.append(result)
        if latency_ms > 0:
            latencies.append(latency_ms)

        # Progreso
        if (i + 1) % 10 == 0:
            print(f"  Evaluados: {i + 1}/{len(test_data)}")

    # Calcular métricas
    exact_matches = sum(1 for r in results if r.is_exact_match)
    semantic_matches = sum(1 for r in results if r.is_semantic_match)
    errors = sum(1 for r in results if r.error)

    metrics = EvaluationMetrics(
        total_examples=len(test_data),
        exact_match_count=exact_matches,
        exact_match_accuracy=exact_matches / len(test_data) * 100,
        semantic_match_count=semantic_matches,
        semantic_match_accuracy=semantic_matches / len(test_data) * 100,
        avg_latency_ms=sum(latencies) / len(latencies) if latencies else 0,
        min_latency_ms=min(latencies) if latencies else 0,
        max_latency_ms=max(latencies) if latencies else 0,
        error_count=errors,
        error_rate=errors / len(test_data) * 100
    )

    return results, metrics


def evaluate_offline(test_data: List[Dict], predictions_file: str) -> Tuple[List[EvaluationResult], EvaluationMetrics]:
    """
    Evalúa predicciones guardadas offline (sin modelo cargado).

    Args:
        test_data: Dataset de test con expected outputs
        predictions_file: Archivo JSON con predicciones generadas

    Returns:
        Tuple de (resultados individuales, métricas agregadas)
    """
    with open(predictions_file, 'r', encoding='utf-8') as f:
        predictions = json.load(f)

    results = []

    for example, pred in zip(test_data, predictions):
        question = example['input']
        expected = example['output']
        generated = pred.get('generated_sql', pred.get('output', ''))
        latency_ms = pred.get('latency_ms', 0)

        is_exact = normalize_sql(generated) == normalize_sql(expected)
        is_semantic = check_semantic_equivalence(generated, expected)

        result = EvaluationResult(
            question=question,
            expected_sql=expected,
            generated_sql=generated,
            is_exact_match=is_exact,
            is_semantic_match=is_semantic,
            latency_ms=latency_ms
        )

        results.append(result)

    # Calcular métricas
    exact_matches = sum(1 for r in results if r.is_exact_match)
    semantic_matches = sum(1 for r in results if r.is_semantic_match)
    latencies = [r.latency_ms for r in results if r.latency_ms > 0]
    errors = sum(1 for r in results if r.error)

    metrics = EvaluationMetrics(
        total_examples=len(test_data),
        exact_match_count=exact_matches,
        exact_match_accuracy=exact_matches / len(test_data) * 100,
        semantic_match_count=semantic_matches,
        semantic_match_accuracy=semantic_matches / len(test_data) * 100,
        avg_latency_ms=sum(latencies) / len(latencies) if latencies else 0,
        min_latency_ms=min(latencies) if latencies else 0,
        max_latency_ms=max(latencies) if latencies else 0,
        error_count=errors,
        error_rate=errors / len(test_data) * 100
    )

    return results, metrics


def print_report(metrics: EvaluationMetrics, results: List[EvaluationResult]):
    """Imprime un reporte de evaluación."""
    print("\n" + "="*60)
    print("REPORTE DE EVALUACIÓN")
    print("="*60)

    print(f"\n📊 Métricas de Accuracy:")
    print(f"   Total ejemplos: {metrics.total_examples}")
    print(f"   Exact match: {metrics.exact_match_count} ({metrics.exact_match_accuracy:.1f}%)")
    print(f"   Semantic match: {metrics.semantic_match_count} ({metrics.semantic_match_accuracy:.1f}%)")

    print(f"\n⏱️ Métricas de Latencia:")
    print(f"   Promedio: {metrics.avg_latency_ms:.0f} ms")
    print(f"   Mínimo: {metrics.min_latency_ms:.0f} ms")
    print(f"   Máximo: {metrics.max_latency_ms:.0f} ms")

    if metrics.error_count > 0:
        print(f"\n❌ Errores: {metrics.error_count} ({metrics.error_rate:.1f}%)")

    # Mostrar algunos errores
    errors = [r for r in results if not r.is_semantic_match]
    if errors:
        print(f"\n📝 Ejemplos de errores (primeros 5):")
        for i, error in enumerate(errors[:5]):
            print(f"\n   {i+1}. Pregunta: {error.question[:60]}...")
            print(f"      Esperado: {error.expected_sql[:60]}...")
            print(f"      Generado: {error.generated_sql[:60]}...")

    print("\n" + "="*60)


def save_results(metrics: EvaluationMetrics, results: List[EvaluationResult], output_dir: str):
    """Guarda los resultados de evaluación."""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # Guardar métricas
    metrics_file = output_path / "evaluation_metrics.json"
    with open(metrics_file, 'w', encoding='utf-8') as f:
        json.dump(asdict(metrics), f, indent=2)

    # Guardar resultados detallados
    results_file = output_path / "evaluation_results.json"
    with open(results_file, 'w', encoding='utf-8') as f:
        json.dump([asdict(r) for r in results], f, ensure_ascii=False, indent=2)

    # Guardar solo errores para análisis
    errors = [r for r in results if not r.is_semantic_match]
    errors_file = output_path / "evaluation_errors.json"
    with open(errors_file, 'w', encoding='utf-8') as f:
        json.dump([asdict(e) for e in errors], f, ensure_ascii=False, indent=2)

    print(f"\n✓ Resultados guardados en {output_path}")
    print(f"   - evaluation_metrics.json")
    print(f"   - evaluation_results.json")
    print(f"   - evaluation_errors.json")


def main():
    parser = argparse.ArgumentParser(description="Evaluar modelo Text-to-SQL")
    parser.add_argument("--test_file", type=str, default="data/processed/test.json",
                        help="Archivo de test")
    parser.add_argument("--predictions_file", type=str, default=None,
                        help="Archivo con predicciones (para evaluación offline)")
    parser.add_argument("--model_path", type=str, default=None,
                        help="Ruta al modelo fine-tuned (para evaluación online)")
    parser.add_argument("--output_dir", type=str, default="results",
                        help="Directorio de salida")

    args = parser.parse_args()

    print("="*60)
    print("EVALUACIÓN DEL MODELO TEXT-TO-SQL")
    print("="*60)

    # Cargar test data
    test_file = Path(__file__).parent / args.test_file
    print(f"\nCargando test data de: {test_file}")
    test_data = load_test_data(test_file)
    print(f"✓ Cargados {len(test_data)} ejemplos de test")

    # Evaluar
    if args.predictions_file:
        # Evaluación offline
        print(f"\nEvaluación offline con predicciones de: {args.predictions_file}")
        results, metrics = evaluate_offline(test_data, args.predictions_file)
    elif args.model_path:
        # Evaluación online con modelo
        print(f"\nCargando modelo de: {args.model_path}")

        try:
            from unsloth import FastLanguageModel

            model, tokenizer = FastLanguageModel.from_pretrained(
                model_name=args.model_path,
                max_seq_length=2048,
                load_in_4bit=True,
            )
            FastLanguageModel.for_inference(model)

            schema = """SCHEMA DE BASE DE DATOS:
- categories(id, name)
- products(id, name, price, category_id, stock)
- customers(id, name, email, country)
- orders(id, customer_id, product_id, quantity, total, created_at)"""

            print("Evaluando...")
            results, metrics = evaluate_with_model(model, tokenizer, test_data, schema)

        except ImportError:
            print("❌ Error: unsloth no está instalado.")
            print("   Ejecuta este script en Google Colab o instala unsloth.")
            return
    else:
        print("❌ Error: Especifica --predictions_file o --model_path")
        return

    # Mostrar reporte
    print_report(metrics, results)

    # Guardar resultados
    output_dir = Path(__file__).parent / args.output_dir
    save_results(metrics, results, output_dir)


if __name__ == "__main__":
    main()
