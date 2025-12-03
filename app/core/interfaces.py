"""
Interfaces (Protocol classes) para el sistema Text-to-SQL.
Siguiendo el principio de Inversión de Dependencias (DIP) de SOLID.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any

from .types import (
    GenerationResult,
    ValidationResult,
    ExecutionResult,
    FormattedResponse,
    DatabaseSchema,
)


class IGenerator(ABC):
    """
    Interface para generadores de SQL.
    Responsabilidad única: Convertir pregunta en español a SQL.
    """

    @abstractmethod
    async def generate(self, question: str, schema: DatabaseSchema) -> GenerationResult:
        """
        Genera una consulta SQL a partir de una pregunta en español.

        Args:
            question: Pregunta en lenguaje natural (español)
            schema: Esquema de la base de datos

        Returns:
            GenerationResult con el SQL generado
        """
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """Nombre del generador (ej: 'gemini', 'llama')."""
        pass


class IValidator(ABC):
    """
    Interface para validadores de SQL.
    Responsabilidad única: Validar un aspecto específico del SQL.
    """

    @abstractmethod
    def validate(self, sql: str) -> ValidationResult:
        """
        Valida el SQL según el criterio específico del validador.

        Args:
            sql: Consulta SQL a validar

        Returns:
            ValidationResult con el resultado de la validación
        """
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """Nombre del validador (ej: 'security', 'syntax')."""
        pass


class IExecutor(ABC):
    """
    Interface para ejecutores de SQL.
    Responsabilidad única: Ejecutar SQL en una base de datos.
    """

    @abstractmethod
    async def execute(
        self,
        sql: str,
        timeout_seconds: float = 5.0,
        max_rows: int = 1000
    ) -> ExecutionResult:
        """
        Ejecuta el SQL en la base de datos.

        Args:
            sql: Consulta SQL a ejecutar
            timeout_seconds: Tiempo máximo de ejecución
            max_rows: Máximo de filas a retornar

        Returns:
            ExecutionResult con los datos o error
        """
        pass

    @abstractmethod
    async def test_connection(self) -> bool:
        """Verifica la conexión a la base de datos."""
        pass


class IFormatter(ABC):
    """
    Interface para formateadores de respuesta.
    Responsabilidad única: Formatear resultados para el usuario.
    """

    @abstractmethod
    def format(
        self,
        question: str,
        sql: str,
        result: ExecutionResult
    ) -> FormattedResponse:
        """
        Formatea el resultado de la ejecución para el usuario.

        Args:
            question: Pregunta original del usuario
            sql: SQL ejecutado
            result: Resultado de la ejecución

        Returns:
            FormattedResponse con resumen y datos formateados
        """
        pass
