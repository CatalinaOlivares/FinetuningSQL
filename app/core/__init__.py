# Core module - Interfaces, types, and exceptions
from .interfaces import IGenerator, IValidator, IExecutor, IFormatter
from .types import (
    GenerationResult,
    ValidationResult,
    ExecutionResult,
    FormattedResponse,
    QueryRequest,
    QueryResponse,
)
from .exceptions import (
    SQLGenerationError,
    SQLValidationError,
    SQLExecutionError,
    SecurityViolationError,
)

__all__ = [
    # Interfaces
    "IGenerator",
    "IValidator",
    "IExecutor",
    "IFormatter",
    # Types
    "GenerationResult",
    "ValidationResult",
    "ExecutionResult",
    "FormattedResponse",
    "QueryRequest",
    "QueryResponse",
    # Exceptions
    "SQLGenerationError",
    "SQLValidationError",
    "SQLExecutionError",
    "SecurityViolationError",
]
