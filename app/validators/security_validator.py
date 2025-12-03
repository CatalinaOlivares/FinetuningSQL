"""
Validador de seguridad para SQL.
Detecta y bloquea operaciones peligrosas.
"""

import re
from typing import List, Set

from app.core.interfaces import IValidator
from app.core.types import ValidationResult


class SecurityValidator(IValidator):
    """
    Validador de seguridad que detecta operaciones SQL peligrosas.

    Bloquea:
    - DROP, DELETE, UPDATE, INSERT, ALTER, TRUNCATE
    - GRANT, REVOKE (permisos)
    - CREATE, REPLACE (DDL)
    - EXECUTE, CALL (procedimientos)
    - Comentarios SQL (posible inyección)
    - Múltiples statements
    """

    # Comandos SQL peligrosos (case-insensitive)
    DANGEROUS_COMMANDS: Set[str] = {
        "DROP",
        "DELETE",
        "UPDATE",
        "INSERT",
        "ALTER",
        "TRUNCATE",
        "GRANT",
        "REVOKE",
        "CREATE",
        "REPLACE",
        "EXECUTE",
        "EXEC",
        "CALL",
        "MERGE",
        "UPSERT",
        "COPY",
        "LOAD",
        "INTO OUTFILE",
        "INTO DUMPFILE",
    }

    # Patrones peligrosos (regex)
    DANGEROUS_PATTERNS = [
        # Comentarios SQL (posible inyección)
        (r"--", "Comentario SQL detectado (posible inyección)"),
        (r"/\*", "Comentario multilínea detectado (posible inyección)"),

        # Múltiples statements
        (r";\s*\w", "Múltiples statements detectados"),

        # Funciones peligrosas de PostgreSQL
        (r"\bpg_sleep\b", "Función pg_sleep detectada (posible DoS)"),
        (r"\bpg_read_file\b", "Función pg_read_file detectada"),
        (r"\bpg_write_file\b", "Función pg_write_file detectada"),
        (r"\blo_import\b", "Función lo_import detectada"),
        (r"\blo_export\b", "Función lo_export detectada"),

        # System commands
        (r"\bcopy\s+.*\s+from\s+program\b", "COPY FROM PROGRAM detectado"),

        # Información del sistema
        (r"\bpg_catalog\b", "Acceso a pg_catalog detectado"),
        (r"\binformation_schema\b", "Acceso a information_schema detectado"),
    ]

    def __init__(self, allow_information_schema: bool = False):
        """
        Inicializa el validador de seguridad.

        Args:
            allow_information_schema: Permitir consultas a information_schema
        """
        self.allow_information_schema = allow_information_schema

    @property
    def name(self) -> str:
        return "security"

    def validate(self, sql: str) -> ValidationResult:
        """
        Valida que el SQL no contenga operaciones peligrosas.

        Args:
            sql: Consulta SQL a validar

        Returns:
            ValidationResult con errores si hay violaciones de seguridad
        """
        errors: List[str] = []
        warnings: List[str] = []

        if not sql or not sql.strip():
            return ValidationResult(
                is_valid=False,
                errors=["SQL vacío"],
                validator_name=self.name
            )

        sql_upper = sql.upper()
        sql_normalized = " ".join(sql.split())  # Normalizar espacios

        # 1. Verificar que sea SELECT
        if not self._is_select_query(sql_upper):
            errors.append(
                "Solo se permiten consultas SELECT. "
                "Operaciones de modificación (INSERT, UPDATE, DELETE) no están permitidas."
            )

        # 2. Buscar comandos peligrosos
        for cmd in self.DANGEROUS_COMMANDS:
            # Buscar como palabra completa (no como parte de otra palabra)
            pattern = rf"\b{cmd}\b"
            if re.search(pattern, sql_upper):
                errors.append(f"Comando peligroso detectado: {cmd}")

        # 3. Buscar patrones peligrosos
        for pattern, message in self.DANGEROUS_PATTERNS:
            # Saltar information_schema si está permitido
            if "information_schema" in pattern and self.allow_information_schema:
                continue

            if re.search(pattern, sql, re.IGNORECASE):
                errors.append(message)

        # 4. Verificar intentos de escape de strings
        if self._has_string_escape_attempt(sql):
            errors.append("Posible intento de inyección SQL detectado")

        # 5. Verificar UNION (posible inyección)
        if re.search(r"\bUNION\b", sql_upper):
            warnings.append(
                "UNION detectado - verificar que sea parte legítima de la consulta"
            )

        return ValidationResult(
            is_valid=len(errors) == 0,
            errors=errors,
            warnings=warnings,
            validator_name=self.name
        )

    def _is_select_query(self, sql_upper: str) -> bool:
        """Verifica que el SQL sea una consulta SELECT."""
        # Remover espacios iniciales y verificar que empiece con SELECT o WITH (CTE)
        sql_trimmed = sql_upper.strip()
        return (
            sql_trimmed.startswith("SELECT") or
            sql_trimmed.startswith("WITH")  # Common Table Expressions
        )

    def _has_string_escape_attempt(self, sql: str) -> bool:
        """Detecta intentos de escape de strings maliciosos."""
        # Patrones comunes de SQL injection
        injection_patterns = [
            r"'\s*OR\s*'",           # ' OR '
            r"'\s*OR\s+1\s*=\s*1",   # ' OR 1=1
            r"'\s*;\s*--",           # '; --
            r"'\s*;\s*DROP",         # '; DROP
            r"1\s*=\s*1",            # 1=1 (tautología)
            r"'\s*=\s*'",            # ' = '
        ]

        for pattern in injection_patterns:
            if re.search(pattern, sql, re.IGNORECASE):
                return True

        return False
