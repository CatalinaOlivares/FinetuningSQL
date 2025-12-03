"""
Excepciones personalizadas para el sistema Text-to-SQL.
"""


class TextToSQLError(Exception):
    """Excepción base para el sistema."""
    pass


class SQLGenerationError(TextToSQLError):
    """Error durante la generación de SQL."""

    def __init__(self, message: str, question: str = "", model: str = ""):
        self.question = question
        self.model = model
        super().__init__(message)


class SQLValidationError(TextToSQLError):
    """Error durante la validación de SQL."""

    def __init__(self, message: str, sql: str = "", validator: str = ""):
        self.sql = sql
        self.validator = validator
        super().__init__(message)


class SecurityViolationError(SQLValidationError):
    """Violación de seguridad detectada en el SQL."""

    def __init__(self, message: str, sql: str = "", violation_type: str = ""):
        self.violation_type = violation_type
        super().__init__(message, sql, validator="security")


class SQLExecutionError(TextToSQLError):
    """Error durante la ejecución de SQL."""

    def __init__(self, message: str, sql: str = "", db_error: str = ""):
        self.sql = sql
        self.db_error = db_error
        super().__init__(message)


class DatabaseConnectionError(TextToSQLError):
    """Error de conexión a la base de datos."""
    pass


class ConfigurationError(TextToSQLError):
    """Error de configuración del sistema."""
    pass
