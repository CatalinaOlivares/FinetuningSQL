# 📋 PROYECTO: NL-to-SQL Analyst

## Documento Estratégico para Implementación

Este documento define QUÉ se va a construir, CÓMO se conectan las partes y la estrategia a seguir. No contiene código, solo la planificación para que Claude Code implemente.

---

## 🎯 Definición del Proyecto

### ¿Qué es?
Un **Analista de Datos Virtual** que permite a usuarios no técnicos consultar bases de datos escribiendo preguntas en español natural.

### ¿Qué problema resuelve?
- Los usuarios de negocio dependen de analistas para consultas simples
- El analista pierde tiempo en consultas rutinarias
- Los datos quedan inaccesibles para quienes no saben SQL

### ¿Cómo lo resuelve?
Un modelo de lenguaje fine-tuned que aprendió a traducir preguntas en español a consultas SQL correctas para un esquema específico.

---

## 🏗️ Visión General del Sistema

```
┌─────────────────────────────────────────────────────────────────────────┐
│                                                                         │
│   USUARIO                                                               │
│   "¿Cuántos clientes hay de Chile?"                                    │
│                                                                         │
│                              │                                          │
│                              ▼                                          │
│                                                                         │
│   ┌─────────────────────────────────────────────────────────────────┐  │
│   │                      INTERFAZ WEB                                │  │
│   │                     (Streamlit)                                  │  │
│   └─────────────────────────────────────────────────────────────────┘  │
│                              │                                          │
│                              ▼                                          │
│   ┌─────────────────────────────────────────────────────────────────┐  │
│   │                      API REST                                    │  │
│   │                     (FastAPI)                                    │  │
│   └─────────────────────────────────────────────────────────────────┘  │
│                              │                                          │
│                              ▼                                          │
│   ┌─────────────────────────────────────────────────────────────────┐  │
│   │                  MOTOR DE PROCESAMIENTO                          │  │
│   │                                                                  │  │
│   │    Generar SQL ──► Validar ──► Ejecutar ──► Formatear           │  │
│   │                                                                  │  │
│   └─────────────────────────────────────────────────────────────────┘  │
│                              │                                          │
│                              ▼                                          │
│   ┌─────────────────────────────────────────────────────────────────┐  │
│   │                     BASE DE DATOS                                │  │
│   │                    (PostgreSQL)                                  │  │
│   └─────────────────────────────────────────────────────────────────┘  │
│                                                                         │
│   RESPUESTA                                                             │
│   "Hay 15 clientes de Chile"                                           │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 🛠️ Tecnologías y Herramientas

### Modelo de IA

| Componente | Tecnología | Justificación |
|------------|------------|---------------|
| Modelo Base | Llama 3.1 8B | Balance entre calidad y recursos |
| Técnica | QLoRA (4-bit) | Permite entrenar en GPU gratuita |
| Framework | Unsloth | 4x más rápido que alternativas |
| Entorno | Google Colab | GPU gratis para entrenamiento |

### Backend

| Componente | Tecnología | Justificación |
|------------|------------|---------------|
| API | FastAPI | Async, rápido, autodocumentado |
| Base de Datos | PostgreSQL | Robusta, ampliamente usada |
| Validación SQL | sqlparse | Parseo y análisis de SQL |
| ORM | SQLAlchemy | Flexibilidad y seguridad |

### Frontend

| Componente | Tecnología | Justificación |
|------------|------------|---------------|
| Interfaz | Streamlit | Rápido para prototipos y demos |
| Gráficos | Plotly | Visualizaciones interactivas |

### Infraestructura

| Componente | Tecnología | Justificación |
|------------|------------|---------------|
| Contenedores | Docker | Portabilidad y reproducibilidad |
| Orquestación | docker-compose | Simple para desarrollo |

---

## 📐 Arquitectura SOLID

### Principios Aplicados

El sistema se diseña siguiendo los 5 principios SOLID para garantizar código mantenible, testeable y extensible.

### Componentes del Sistema

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         COMPONENTES SOLID                               │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│   ┌─────────────────────────────────────────────────────────────────┐  │
│   │                     QUERY SERVICE                                │  │
│   │                    (Orquestador)                                 │  │
│   │                                                                  │  │
│   │   Responsabilidad: Coordinar el flujo completo de una consulta  │  │
│   │   Dependencias: Solo interfaces, nunca implementaciones         │  │
│   └─────────────────────────────────────────────────────────────────┘  │
│                              │                                          │
│        ┌─────────────────────┼─────────────────────┐                   │
│        │                     │                     │                   │
│        ▼                     ▼                     ▼                   │
│   ┌──────────┐         ┌──────────┐         ┌──────────┐              │
│   │GENERADOR │         │VALIDADOR │         │ EJECUTOR │              │
│   │          │         │          │         │          │              │
│   │Convierte │         │Verifica  │         │Ejecuta   │              │
│   │pregunta  │         │seguridad │         │SQL en BD │              │
│   │a SQL     │         │y sintaxis│         │          │              │
│   └──────────┘         └──────────┘         └──────────┘              │
│        │                     │                     │                   │
│        ▼                     ▼                     ▼                   │
│   Implementaciones:    Implementaciones:    Implementaciones:         │
│   - LlamaGenerator     - SecurityValidator  - PostgresExecutor        │
│   - OpenAIGenerator    - SyntaxValidator    - MockExecutor            │
│   - MockGenerator      - SchemaValidator                              │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### Responsabilidad de Cada Componente

| Componente | Responsabilidad Única | Razón de Cambio |
|------------|----------------------|-----------------|
| **Generador** | Convertir pregunta a SQL | Cambio de modelo de IA |
| **Validador de Seguridad** | Detectar operaciones peligrosas | Cambio en reglas de seguridad |
| **Validador de Sintaxis** | Verificar SQL válido | Cambio en parser |
| **Validador de Schema** | Verificar tablas existentes | Cambio en estructura de BD |
| **Ejecutor** | Ejecutar SQL en BD | Cambio de base de datos |
| **Formateador** | Convertir resultado a texto | Cambio en formato de respuesta |
| **QueryService** | Orquestar el flujo | Cambio en flujo de negocio |

### Extensibilidad del Sistema

```
┌─────────────────────────────────────────────────────────────────────────┐
│                     EXTENSIBILIDAD (Open/Closed)                        │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│   Para agregar un NUEVO MODELO (ej: GPT-5):                            │
│   ├── Crear GPT5Generator que implemente IGenerator                    │
│   ├── NO modificar QueryService                                        │
│   └── NO modificar otros generadores                                   │
│                                                                         │
│   Para agregar una NUEVA BASE DE DATOS (ej: MySQL):                    │
│   ├── Crear MySQLExecutor que implemente IExecutor                     │
│   ├── NO modificar QueryService                                        │
│   └── NO modificar otros ejecutores                                    │
│                                                                         │
│   Para agregar una NUEVA VALIDACIÓN:                                   │
│   ├── Crear NuevoValidator que implemente IValidator                   │
│   ├── Agregarlo al CompositeValidator                                  │
│   └── NO modificar validadores existentes                              │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 📁 Estructura de Carpetas

```
FinetuningSQL/
│
├── app/                            # APLICACIÓN PRINCIPAL
│   │
│   ├── core/                       # Núcleo: Interfaces y tipos
│   │   ├── interfaces.py           # Contratos (IGenerator, IValidator, etc.)
│   │   ├── types.py                # Estructuras de datos (DTOs)
│   │   └── exceptions.py           # Errores personalizados
│   │
│   ├── generators/                 # Implementaciones de generadores
│   │   ├── llama_generator.py      # Usa modelo Llama fine-tuned
│   │   └── mock_generator.py       # Para testing
│   │
│   ├── validators/                 # Implementaciones de validadores
│   │   ├── security_validator.py   # Detecta DROP, DELETE, etc.
│   │   ├── syntax_validator.py     # Verifica sintaxis SQL
│   │   └── composite_validator.py  # Combina múltiples validadores
│   │
│   ├── executors/                  # Implementaciones de ejecutores
│   │   ├── postgres_executor.py    # Ejecuta en PostgreSQL
│   │   └── mock_executor.py        # Para testing
│   │
│   ├── formatters/                 # Implementaciones de formateadores
│   │   └── natural_formatter.py    # Respuesta en lenguaje natural
│   │
│   ├── services/                   # Lógica de negocio
│   │   └── query_service.py        # Orquestador principal
│   │
│   └── config/                     # Configuración
│       ├── settings.py             # Variables de entorno
│       └── dependencies.py         # Inyección de dependencias
│
├── api/                            # API REST (FastAPI)
│   ├── main.py                     # Entry point
│   └── routes/                     # Endpoints organizados
│
├── frontend/                       # INTERFAZ WEB (Streamlit)
│   └── main.py                     # Aplicación Streamlit
│
├── data/                           # DATOS
│   ├── schema.sql                  # Estructura de tablas
│   ├── seed_data.sql               # Datos de prueba
│   └── training_data.json          # Dataset para fine-tuning
│
├── training/                       # FINE-TUNING
│   ├── prepare_dataset.py          # Genera dataset en formato correcto
│   ├── fine_tune.ipynb             # Notebook para Google Colab
│   └── evaluate.py                 # Evalúa calidad del modelo
│
├── tests/                          # TESTING
│   ├── test_generators.py
│   ├── test_validators.py
│   ├── test_executors.py
│   └── test_integration.py
│
├── docker/                         # INFRAESTRUCTURA
│   ├── Dockerfile
│   └── docker-compose.yml
│
└── docs/                           # DOCUMENTACIÓN
    ├── PLANIFICACION.md
    ├── ARQUITECTURA.md
    ├── ARQUITECTURA_SOLID.md
    └── FINE_TUNING.md
```

---

## 🔄 Flujo de Datos

### Flujo de una Consulta

```
1. ENTRADA
   Usuario escribe: "¿Cuáles son los 5 productos más vendidos?"
   
                              │
                              ▼
                              
2. GENERACIÓN
   El Generador recibe la pregunta + esquema de BD
   Usa el modelo fine-tuned para producir SQL
   Salida: "SELECT p.name, SUM(o.quantity)..."
   
                              │
                              ▼
                              
3. VALIDACIÓN
   El SQL pasa por múltiples validadores:
   
   ┌─────────────────────┐
   │ SecurityValidator   │──► ¿Tiene DROP, DELETE? ──► Si: RECHAZAR
   └─────────────────────┘
              │
              ▼
   ┌─────────────────────┐
   │ SyntaxValidator     │──► ¿Sintaxis correcta? ──► Si error: RECHAZAR
   └─────────────────────┘
              │
              ▼
   ┌─────────────────────┐
   │ SchemaValidator     │──► ¿Tablas existen? ──► Si no: RECHAZAR
   └─────────────────────┘
   
                              │
                              ▼
                              
4. EJECUCIÓN
   El Ejecutor corre el SQL en PostgreSQL
   Aplica timeout (5 segundos) y límite de filas (1000)
   Salida: Lista de resultados
   
                              │
                              ▼
                              
5. FORMATEO
   El Formateador convierte los datos a lenguaje natural
   Entrada: [{"name": "iPhone", "total": 8}, ...]
   Salida: "Los 5 productos más vendidos son: 1. iPhone (8 unidades)..."
   
                              │
                              ▼
                              
6. RESPUESTA
   Se entrega al usuario:
   - Respuesta en lenguaje natural
   - SQL generado (para transparencia)
   - Datos en tabla (opcional)
```

---

## 🧠 Pipeline de Fine-Tuning

### Etapas del Entrenamiento

```
ETAPA 1: PREPARACIÓN DE DATOS
├── Crear 600 pares de ejemplos (pregunta → SQL)
├── Distribuir por complejidad:
│   ├── 150 consultas simples (SELECT básico)
│   ├── 150 con filtros (WHERE)
│   ├── 100 con agregaciones (COUNT, SUM)
│   ├── 80 con JOINs
│   ├── 70 con GROUP BY
│   └── 50 complejas (subqueries)
├── Dividir: 80% entrenamiento, 10% validación, 10% test
└── Formatear en estructura Alpaca (instruction, input, output)

                              │
                              ▼

ETAPA 2: ENTRENAMIENTO EN COLAB
├── Cargar modelo base (Llama 3.1 8B quantizado)
├── Aplicar adaptadores LoRA (solo 0.1% de parámetros)
├── Entrenar por 3 epochs (~2 horas en T4)
├── Monitorear loss y métricas
└── Guardar adaptadores entrenados

                              │
                              ▼

ETAPA 3: EVALUACIÓN
├── Probar con dataset de test (60 ejemplos)
├── Medir métricas:
│   ├── % SQL con sintaxis válida
│   ├── % SQL que ejecuta sin error
│   └── % SQL que retorna resultado correcto
└── Comparar con modelo base sin fine-tuning

                              │
                              ▼

ETAPA 4: INTEGRACIÓN
├── Exportar modelo a formato compatible
├── Integrar en LlamaGenerator
└── Probar end-to-end con la aplicación
```

### Métricas Esperadas

| Métrica | Modelo Base | Después de Fine-tuning |
|---------|-------------|------------------------|
| Sintaxis válida | ~65% | >95% |
| Ejecución exitosa | ~45% | >92% |
| Resultado correcto | ~38% | >87% |

---

## 🗄️ Modelo de Datos

### Dominio: E-commerce "TechStore"

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        MODELO DE DATOS                                  │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│   CATEGORIES                                                            │
│   ├── id (PK)                                                          │
│   ├── name (único)                                                     │
│   └── description                                                      │
│          │                                                              │
│          │ 1:N                                                          │
│          ▼                                                              │
│   PRODUCTS                         CUSTOMERS                            │
│   ├── id (PK)                      ├── id (PK)                         │
│   ├── name                         ├── name                            │
│   ├── category_id (FK)             ├── email (único)                   │
│   ├── price                        ├── country                         │
│   └── stock                        └── city                            │
│          │                                │                             │
│          │ 1:N                            │ 1:N                         │
│          └──────────┐      ┌──────────────┘                            │
│                     │      │                                            │
│                     ▼      ▼                                            │
│                    ORDERS                                               │
│                    ├── id (PK)                                         │
│                    ├── customer_id (FK)                                │
│                    ├── product_id (FK)                                 │
│                    ├── quantity                                        │
│                    ├── total                                           │
│                    ├── status                                          │
│                    └── created_at                                      │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### Datos de Prueba Incluidos

| Tabla | Cantidad | Descripción |
|-------|----------|-------------|
| categories | 8 | Electrónica, Gaming, Audio, etc. |
| customers | 50 | De Chile, Argentina, México, España, Colombia |
| products | 42 | iPhones, MacBooks, PlayStation, etc. |
| orders | 100+ | Distribuidas en los últimos 6 meses |

---

## 🔒 Reglas de Seguridad

### Validación de SQL

```
OPERACIONES PERMITIDAS:
└── SELECT (únicamente)

OPERACIONES BLOQUEADAS:
├── DROP      (eliminar tablas)
├── DELETE    (borrar datos)
├── UPDATE    (modificar datos)
├── INSERT    (agregar datos)
├── TRUNCATE  (vaciar tablas)
├── ALTER     (modificar estructura)
├── CREATE    (crear objetos)
├── GRANT     (dar permisos)
├── REVOKE    (quitar permisos)
└── EXEC      (ejecutar procedimientos)

LÍMITES:
├── Timeout: 5 segundos máximo
├── Filas: 1000 máximo por consulta
└── Tablas: Solo las definidas en el esquema
```

### Usuario de Base de Datos

Se debe crear un usuario con permisos mínimos que SOLO pueda hacer SELECT en las tablas permitidas. Nunca usar el usuario admin para la aplicación.

---

## 🧪 Estrategia de Testing

### Niveles de Test

```
TESTS UNITARIOS (por componente)
├── test_generators.py
│   └── Verifica que el generador produce SQL para distintas preguntas
│
├── test_validators.py
│   ├── Verifica que SecurityValidator detecta operaciones peligrosas
│   ├── Verifica que SyntaxValidator detecta SQL malformado
│   └── Verifica que SchemaValidator detecta tablas inexistentes
│
├── test_executors.py
│   └── Verifica que el ejecutor maneja errores correctamente
│
└── test_formatters.py
    └── Verifica que el formateador produce texto legible

TESTS DE INTEGRACIÓN
└── test_integration.py
    ├── Flujo completo desde pregunta hasta respuesta
    ├── Manejo de errores en cada etapa
    └── Casos edge (preguntas ambiguas, SQL inválido, etc.)
```

### Uso de Mocks

Para testing, cada componente tiene una versión Mock que simula comportamiento sin dependencias externas:
- MockGenerator: Retorna SQL predefinido
- MockValidator: Retorna validación configurable
- MockExecutor: Retorna resultados predefinidos

Esto permite testear el QueryService sin necesidad de modelo real ni base de datos.

---

## 📋 Checklist de Implementación

### Fase 1: Infraestructura Base
- [ ] Crear estructura de carpetas según especificación
- [ ] Configurar PostgreSQL con Docker
- [ ] Ejecutar schema.sql y seed_data.sql
- [ ] Configurar variables de entorno (.env)

### Fase 2: Core (Interfaces)
- [ ] Definir interfaces en app/core/interfaces.py
- [ ] Definir tipos de datos en app/core/types.py
- [ ] Definir excepciones en app/core/exceptions.py

### Fase 3: Implementaciones
- [ ] Implementar SecurityValidator
- [ ] Implementar SyntaxValidator
- [ ] Implementar CompositeValidator
- [ ] Implementar PostgresExecutor
- [ ] Implementar NaturalFormatter
- [ ] Implementar MockGenerator (temporal hasta tener modelo)

### Fase 4: Orquestación
- [ ] Implementar QueryService
- [ ] Configurar inyección de dependencias
- [ ] Crear tests unitarios

### Fase 5: API y Frontend
- [ ] Crear endpoints FastAPI
- [ ] Crear interfaz Streamlit
- [ ] Tests de integración

### Fase 6: Fine-Tuning
- [ ] Generar dataset de entrenamiento (600 pares)
- [ ] Crear notebook de Colab
- [ ] Entrenar modelo
- [ ] Evaluar métricas
- [ ] Implementar LlamaGenerator con modelo real

### Fase 7: Finalización
- [ ] Dockerizar aplicación completa
- [ ] Documentar API
- [ ] Crear demo
- [ ] README final

---

## 🎯 Criterios de Éxito

| Criterio | Objetivo |
|----------|----------|
| Accuracy del modelo | >87% de respuestas correctas |
| Latencia | <2 segundos por consulta |
| Cobertura de tests | >80% |
| Seguridad | 0 operaciones peligrosas permitidas |
| Disponibilidad | Funciona en Docker sin configuración adicional |

---

*Documento creado para ser usado como contexto por Claude Code durante la implementación.*
