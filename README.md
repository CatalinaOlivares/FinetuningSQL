# FinetuningSQL - NL-to-SQL con Llama Fine-tuned

Sistema de IA que traduce preguntas en español a consultas SQL usando un modelo Llama 3.1 8B fine-tuned.

## Objetivo del Proyecto

Aprender el proceso completo de fine-tuning de LLMs a través de un caso práctico de Text-to-SQL.

## Lo que Aprenderás

1. **Preparación de datasets** para fine-tuning
2. **Técnicas de cuantización** (QLoRA, 4-bit)
3. **Entrenamiento con Unsloth** (optimizado para recursos limitados)
4. **Evaluación de modelos** (métricas de accuracy, latencia)
5. **Integración de modelos** en aplicaciones reales

## Arquitectura

```
Usuario → Streamlit → FastAPI → QueryService
                                    │
              ┌─────────────────────┼─────────────────────┐
              ▼                     ▼                     ▼
         LlamaGenerator       PostgreSQL              Validators
        (modelo fine-tuned)  (datos negocio)     (seguridad, sintaxis)
```

## Requisitos

- Python 3.10+
- Docker y Docker Compose
- Google Colab (para fine-tuning)
- API Key de Gemini (opcional, para baseline)

## Inicio Rápido

### 1. Clonar y configurar

```bash
cd FinetuningSQL
cp .env.example .env
# Edita .env con tus configuraciones
```

### 2. Levantar base de datos

```bash
cd docker
docker-compose up -d
```

### 3. Verificar base de datos

```bash
pip install psycopg2-binary
python scripts/verify_db.py
```

### 4. Instalar dependencias

```bash
pip install -r requirements.txt
```

## Estructura del Proyecto

```
FinetuningSQL/
├── app/                    # Aplicación principal
│   ├── core/              # Interfaces y tipos
│   ├── generators/        # LlamaGenerator, GeminiGenerator
│   ├── validators/        # SecurityValidator, SyntaxValidator
│   ├── executors/         # PostgresExecutor
│   ├── formatters/        # NaturalFormatter
│   └── services/          # QueryService
├── api/                   # FastAPI endpoints
├── frontend/              # Streamlit UI
├── training/              # Fine-tuning
│   ├── data/             # Datasets
│   ├── fine_tune.ipynb   # Notebook para Colab
│   └── evaluate.py       # Evaluación
├── data/                  # Schema y seed data
├── docker/               # Docker compose
└── scripts/              # Utilidades
```

## Fases del Proyecto

- [x] **Fase 1**: Infraestructura (Docker + PostgreSQL)
- [ ] **Fase 2**: Dataset de entrenamiento (1000 ejemplos)
- [ ] **Fase 3**: Fine-tuning en Google Colab
- [ ] **Fase 4**: Evaluación del modelo
- [ ] **Fase 5**: Integración en aplicación
- [ ] **Fase 6**: Documentación y comparación

## Base de Datos TechStore

| Tabla | Registros | Descripción |
|-------|-----------|-------------|
| categories | 8 | Categorías de productos |
| products | 42 | Productos tecnológicos |
| customers | 50 | Clientes de 5 países |
| orders | 100+ | Órdenes de los últimos 6 meses |

## Licencia

MIT
