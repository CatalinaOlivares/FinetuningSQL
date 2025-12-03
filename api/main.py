"""
API FastAPI para el sistema Text-to-SQL.
"""

import os
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.core.types import QueryRequest, QueryStatus
from app.services.query_service import QueryService, create_query_service


# ============================================
# Pydantic Models para API
# ============================================

class QueryRequestModel(BaseModel):
    """Request body para /query endpoint."""
    question: str = Field(
        ...,
        min_length=3,
        max_length=500,
        description="Pregunta en español",
        json_schema_extra={"example": "¿Cuántos productos hay en total?"}
    )
    include_sql: bool = Field(
        default=True,
        description="Incluir SQL generado en la respuesta"
    )
    max_rows: int = Field(
        default=100,
        ge=1,
        le=1000,
        description="Máximo de filas a retornar"
    )


class QueryResponseModel(BaseModel):
    """Response body para /query endpoint."""
    status: str
    question: str
    sql: Optional[str] = None
    result: Optional[dict] = None
    error: Optional[str] = None
    processing_time_ms: float


class HealthResponse(BaseModel):
    """Response body para /health endpoint."""
    status: str
    generator: str
    validators: list
    database_connected: bool


# ============================================
# App Setup
# ============================================

# Variable global para el servicio
query_service: Optional[QueryService] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle manager para inicializar y cerrar recursos."""
    global query_service

    # Startup
    print("🚀 Iniciando API Text-to-SQL...")

    try:
        query_service = await create_query_service()
        health = await query_service.health_check()
        print(f"✓ Servicio inicializado: {health}")
    except Exception as e:
        print(f"⚠ Error inicializando servicio: {e}")
        print("  La API funcionará pero algunas features pueden fallar")

    yield

    # Shutdown
    print("👋 Cerrando API...")
    if query_service:
        await query_service.executor.close()
        await query_service.generator.close()


# Crear app FastAPI
app = FastAPI(
    title="TechStore Text-to-SQL API",
    description="""
API que convierte preguntas en español a consultas SQL.

## Características
- Generación de SQL usando IA (Gemini/Llama)
- Validación de seguridad (solo SELECT)
- Ejecución en PostgreSQL
- Respuestas en lenguaje natural

## Ejemplo de uso
```python
import requests

response = requests.post(
    "http://localhost:8000/query",
    json={"question": "¿Cuántos clientes hay de Chile?"}
)
print(response.json())
```
    """,
    version="1.0.0",
    lifespan=lifespan
)

# CORS para permitir requests del frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, restringir a dominios específicos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================
# Dependency Injection
# ============================================

async def get_query_service() -> QueryService:
    """Dependency para obtener el QueryService."""
    if query_service is None:
        raise HTTPException(
            status_code=503,
            detail="Servicio no disponible. Verifica la configuración."
        )
    return query_service


# ============================================
# Endpoints
# ============================================

@app.get("/", tags=["Root"])
async def root():
    """Endpoint raíz con información básica."""
    return {
        "message": "TechStore Text-to-SQL API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check(service: QueryService = Depends(get_query_service)):
    """Verifica el estado del servicio."""
    return await service.health_check()


@app.post("/query", response_model=QueryResponseModel, tags=["Query"])
async def process_query(
    request: QueryRequestModel,
    service: QueryService = Depends(get_query_service)
):
    """
    Procesa una pregunta en español y retorna el resultado SQL.

    ### Ejemplos de preguntas:
    - "¿Cuántos productos hay en total?"
    - "¿Cuáles son los 5 productos más caros?"
    - "¿Cuántos clientes hay de cada país?"
    - "¿Cuál es el total de ventas por categoría?"
    """
    # Convertir a QueryRequest interno
    query_request = QueryRequest(
        question=request.question,
        include_sql=request.include_sql,
        max_rows=request.max_rows
    )

    # Procesar
    response = await service.process_query(query_request)

    # Convertir a response model
    result_dict = None
    if response.result:
        result_dict = {
            "summary": response.result.summary,
            "data": response.result.data,
            "visualization_type": response.result.visualization_type,
        }

    return QueryResponseModel(
        status=response.status.value,
        question=response.question,
        sql=response.sql if response.sql else None,
        result=result_dict,
        error=response.error if response.error else None,
        processing_time_ms=response.processing_time_ms
    )


@app.get("/schema", tags=["Schema"])
async def get_schema():
    """Retorna el schema de la base de datos TechStore."""
    from app.core.types import TECHSTORE_SCHEMA

    return {
        "database": "TechStore",
        "description": TECHSTORE_SCHEMA.description,
        "tables": TECHSTORE_SCHEMA.tables,
        "relationships": TECHSTORE_SCHEMA.relationships
    }


@app.get("/examples", tags=["Examples"])
async def get_examples():
    """Retorna ejemplos de preguntas válidas."""
    return {
        "examples": [
            {
                "question": "¿Cuántos productos hay en total?",
                "category": "Conteo simple"
            },
            {
                "question": "¿Cuáles son los 5 productos más caros?",
                "category": "Ordenamiento y límite"
            },
            {
                "question": "¿Cuántos clientes hay de cada país?",
                "category": "Agrupación"
            },
            {
                "question": "¿Cuál es el total de ventas por categoría?",
                "category": "Agregación con JOIN"
            },
            {
                "question": "¿Qué productos tienen precio mayor al promedio?",
                "category": "Subquery"
            },
            {
                "question": "¿Cuáles clientes no han realizado ninguna compra?",
                "category": "NOT IN / NOT EXISTS"
            },
            {
                "question": "¿Cuál es el producto más vendido?",
                "category": "Agregación ordenada"
            },
            {
                "question": "¿Qué clientes de Chile han gastado más de 1000?",
                "category": "Filtros múltiples"
            }
        ]
    }


# ============================================
# Run with uvicorn
# ============================================

if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("API_PORT", "8000"))
    host = os.getenv("API_HOST", "0.0.0.0")

    print(f"🚀 Iniciando servidor en http://{host}:{port}")
    print(f"📚 Documentación en http://{host}:{port}/docs")

    uvicorn.run(
        "api.main:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )
