"""
Tipos de datos para el sistema Text-to-SQL.
Usando dataclasses para claridad y type hints.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from datetime import datetime
from enum import Enum


class QueryStatus(Enum):
    """Estado de una consulta."""
    SUCCESS = "success"
    ERROR = "error"
    VALIDATION_FAILED = "validation_failed"
    EXECUTION_FAILED = "execution_failed"


@dataclass
class GenerationResult:
    """Resultado de la generación de SQL."""
    sql: str
    confidence: float = 0.0
    model_used: str = ""
    latency_ms: float = 0.0
    raw_response: str = ""


@dataclass
class ValidationResult:
    """Resultado de la validación de SQL."""
    is_valid: bool
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    validator_name: str = ""


@dataclass
class ExecutionResult:
    """Resultado de la ejecución de SQL."""
    success: bool
    data: List[Dict[str, Any]] = field(default_factory=list)
    columns: List[str] = field(default_factory=list)
    row_count: int = 0
    execution_time_ms: float = 0.0
    error: str = ""


@dataclass
class FormattedResponse:
    """Respuesta formateada para el usuario."""
    summary: str
    data: List[Dict[str, Any]] = field(default_factory=list)
    visualization_type: Optional[str] = None  # table, chart, single_value
    sql_executed: str = ""


@dataclass
class QueryRequest:
    """Solicitud de consulta del usuario."""
    question: str
    include_sql: bool = True
    max_rows: int = 100
    timeout_seconds: float = 5.0


@dataclass
class QueryResponse:
    """Respuesta completa al usuario."""
    status: QueryStatus
    question: str
    sql: str = ""
    result: Optional[FormattedResponse] = None
    error: str = ""
    processing_time_ms: float = 0.0
    timestamp: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        """Convierte a diccionario para JSON."""
        return {
            "status": self.status.value,
            "question": self.question,
            "sql": self.sql,
            "result": {
                "summary": self.result.summary,
                "data": self.result.data,
                "visualization_type": self.result.visualization_type,
            } if self.result else None,
            "error": self.error,
            "processing_time_ms": self.processing_time_ms,
            "timestamp": self.timestamp.isoformat(),
        }


@dataclass
class DatabaseSchema:
    """Esquema de base de datos para contexto."""
    tables: Dict[str, List[str]]  # tabla -> columnas
    relationships: List[str]
    description: str = ""

    def to_prompt_string(self) -> str:
        """Convierte el schema a string para el prompt."""
        lines = ["SCHEMA DE BASE DE DATOS:"]
        for table, columns in self.tables.items():
            lines.append(f"- {table}({', '.join(columns)})")

        if self.relationships:
            lines.append("\nRELACIONES:")
            for rel in self.relationships:
                lines.append(f"- {rel}")

        return "\n".join(lines)


# Schema predefinido de TechStore
TECHSTORE_SCHEMA = DatabaseSchema(
    tables={
        "categories": ["id", "name"],
        "products": ["id", "name", "price", "category_id", "stock"],
        "customers": ["id", "name", "email", "country"],
        "orders": ["id", "customer_id", "product_id", "quantity", "total", "created_at"],
    },
    relationships=[
        "products.category_id → categories.id",
        "orders.customer_id → customers.id",
        "orders.product_id → products.id",
    ],
    description="Base de datos de tienda de tecnología TechStore"
)
