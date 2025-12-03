"""
QueryService: Orquestador principal del sistema Text-to-SQL.
Coordina generación, validación, ejecución y formateo.
"""

import time
from typing import List, Optional

from app.core.interfaces import IGenerator, IValidator, IExecutor, IFormatter
from app.core.types import (
    QueryRequest,
    QueryResponse,
    QueryStatus,
    DatabaseSchema,
    TECHSTORE_SCHEMA,
)
from app.core.exceptions import (
    SQLGenerationError,
    SQLValidationError,
    SQLExecutionError,
    SecurityViolationError,
)


class QueryService:
    """
    Servicio principal que orquesta el flujo completo de Text-to-SQL.

    Flujo:
    1. Recibe pregunta en español
    2. Genera SQL usando IGenerator
    3. Valida SQL con lista de IValidators
    4. Ejecuta SQL con IExecutor
    5. Formatea resultado con IFormatter
    6. Retorna QueryResponse

    Principios SOLID aplicados:
    - Single Responsibility: Solo orquesta, no implementa lógica
    - Open/Closed: Extensible via inyección de dependencias
    - Liskov Substitution: Acepta cualquier implementación de interfaces
    - Interface Segregation: Interfaces pequeñas y específicas
    - Dependency Inversion: Depende de abstracciones, no de implementaciones
    """

    def __init__(
        self,
        generator: IGenerator,
        validators: List[IValidator],
        executor: IExecutor,
        formatter: IFormatter,
        schema: Optional[DatabaseSchema] = None,
    ):
        """
        Inicializa el QueryService con sus dependencias.

        Args:
            generator: Generador de SQL (Gemini, Llama, etc.)
            validators: Lista de validadores a aplicar en orden
            executor: Ejecutor de SQL (PostgreSQL, etc.)
            formatter: Formateador de respuestas
            schema: Esquema de BD (default: TechStore)
        """
        self.generator = generator
        self.validators = validators
        self.executor = executor
        self.formatter = formatter
        self.schema = schema or TECHSTORE_SCHEMA

    async def process_query(self, request: QueryRequest) -> QueryResponse:
        """
        Procesa una consulta completa de Text-to-SQL.

        Args:
            request: QueryRequest con la pregunta del usuario

        Returns:
            QueryResponse con el resultado o error
        """
        start_time = time.time()

        try:
            # 1. Generar SQL
            generation_result = await self.generator.generate(
                question=request.question,
                schema=self.schema
            )
            sql = generation_result.sql

            # 2. Validar SQL
            for validator in self.validators:
                validation_result = validator.validate(sql)

                if not validation_result.is_valid:
                    # Si es error de seguridad, lanzar excepción específica
                    if validator.name == "security":
                        raise SecurityViolationError(
                            message="; ".join(validation_result.errors),
                            sql=sql,
                            violation_type="blocked_operation"
                        )
                    else:
                        raise SQLValidationError(
                            message="; ".join(validation_result.errors),
                            sql=sql,
                            validator=validator.name
                        )

            # 3. Ejecutar SQL
            execution_result = await self.executor.execute(
                sql=sql,
                timeout_seconds=request.timeout_seconds,
                max_rows=request.max_rows
            )

            # 4. Formatear resultado
            formatted = self.formatter.format(
                question=request.question,
                sql=sql,
                result=execution_result
            )

            processing_time_ms = (time.time() - start_time) * 1000

            return QueryResponse(
                status=QueryStatus.SUCCESS,
                question=request.question,
                sql=sql if request.include_sql else "",
                result=formatted,
                processing_time_ms=processing_time_ms
            )

        except SecurityViolationError as e:
            return QueryResponse(
                status=QueryStatus.VALIDATION_FAILED,
                question=request.question,
                sql="",
                error=f"Operación no permitida: {str(e)}",
                processing_time_ms=(time.time() - start_time) * 1000
            )

        except SQLValidationError as e:
            return QueryResponse(
                status=QueryStatus.VALIDATION_FAILED,
                question=request.question,
                sql=e.sql,
                error=f"Error de validación ({e.validator}): {str(e)}",
                processing_time_ms=(time.time() - start_time) * 1000
            )

        except SQLGenerationError as e:
            return QueryResponse(
                status=QueryStatus.ERROR,
                question=request.question,
                error=f"Error generando SQL: {str(e)}",
                processing_time_ms=(time.time() - start_time) * 1000
            )

        except SQLExecutionError as e:
            return QueryResponse(
                status=QueryStatus.EXECUTION_FAILED,
                question=request.question,
                sql=e.sql,
                error=f"Error ejecutando consulta: {str(e)}",
                processing_time_ms=(time.time() - start_time) * 1000
            )

        except Exception as e:
            return QueryResponse(
                status=QueryStatus.ERROR,
                question=request.question,
                error=f"Error inesperado: {str(e)}",
                processing_time_ms=(time.time() - start_time) * 1000
            )

    async def health_check(self) -> dict:
        """Verifica el estado del servicio."""
        db_ok = await self.executor.test_connection()

        return {
            "status": "healthy" if db_ok else "unhealthy",
            "generator": self.generator.name,
            "validators": [v.name for v in self.validators],
            "database_connected": db_ok,
        }


# Factory function para crear el servicio con configuración por defecto
async def create_query_service(
    gemini_api_key: Optional[str] = None
) -> QueryService:
    """
    Crea una instancia de QueryService con configuración por defecto.

    Args:
        gemini_api_key: API key de Gemini (opcional, usa env var si no se provee)

    Returns:
        QueryService configurado y listo para usar
    """
    from app.generators import GeminiGenerator
    from app.validators import SecurityValidator, SyntaxValidator
    from app.executors import PostgresExecutor
    from app.formatters import NaturalFormatter

    # Crear componentes
    generator = GeminiGenerator(api_key=gemini_api_key)
    validators = [
        SecurityValidator(),  # Primero seguridad
        SyntaxValidator(),    # Luego sintaxis
    ]
    executor = PostgresExecutor()
    formatter = NaturalFormatter()

    return QueryService(
        generator=generator,
        validators=validators,
        executor=executor,
        formatter=formatter
    )
