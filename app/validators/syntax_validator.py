"""
Validador de sintaxis SQL.
Verifica que el SQL sea sintácticamente válido.
"""

import re
from typing import List, Tuple

from app.core.interfaces import IValidator
from app.core.types import ValidationResult


class SyntaxValidator(IValidator):
    """
    Validador de sintaxis SQL básico.

    Verifica:
    - Paréntesis balanceados
    - Comillas balanceadas
    - Palabras clave básicas presentes
    - Estructura general del SELECT
    """

    # Palabras clave que deben estar presentes en un SELECT válido
    REQUIRED_KEYWORDS = {"SELECT"}

    # Palabras clave válidas de SQL
    VALID_KEYWORDS = {
        "SELECT", "FROM", "WHERE", "AND", "OR", "NOT", "IN", "LIKE",
        "BETWEEN", "IS", "NULL", "ORDER", "BY", "ASC", "DESC",
        "GROUP", "HAVING", "LIMIT", "OFFSET", "JOIN", "LEFT", "RIGHT",
        "INNER", "OUTER", "FULL", "CROSS", "ON", "AS", "DISTINCT",
        "COUNT", "SUM", "AVG", "MIN", "MAX", "CASE", "WHEN", "THEN",
        "ELSE", "END", "CAST", "COALESCE", "NULLIF", "EXISTS",
        "ALL", "ANY", "UNION", "INTERSECT", "EXCEPT", "WITH",
        "OVER", "PARTITION", "ROW_NUMBER", "RANK", "DENSE_RANK",
        "LAG", "LEAD", "FIRST_VALUE", "LAST_VALUE", "TRUE", "FALSE",
        "CURRENT_DATE", "CURRENT_TIMESTAMP", "INTERVAL", "EXTRACT",
        "DATE_TRUNC", "TO_CHAR", "PERCENTILE_CONT", "WITHIN", "FILTER",
    }

    @property
    def name(self) -> str:
        return "syntax"

    def validate(self, sql: str) -> ValidationResult:
        """
        Valida la sintaxis básica del SQL.

        Args:
            sql: Consulta SQL a validar

        Returns:
            ValidationResult con errores de sintaxis
        """
        errors: List[str] = []
        warnings: List[str] = []

        if not sql or not sql.strip():
            return ValidationResult(
                is_valid=False,
                errors=["SQL vacío"],
                validator_name=self.name
            )

        sql = sql.strip()

        # 1. Verificar paréntesis balanceados
        paren_error = self._check_balanced_parentheses(sql)
        if paren_error:
            errors.append(paren_error)

        # 2. Verificar comillas balanceadas
        quote_error = self._check_balanced_quotes(sql)
        if quote_error:
            errors.append(quote_error)

        # 3. Verificar palabras clave requeridas
        sql_upper = sql.upper()
        for keyword in self.REQUIRED_KEYWORDS:
            if keyword not in sql_upper:
                errors.append(f"Palabra clave requerida no encontrada: {keyword}")

        # 4. Verificar estructura básica del SELECT
        structure_errors = self._check_select_structure(sql)
        errors.extend(structure_errors)

        # 5. Verificar que no haya errores obvios de sintaxis
        obvious_errors = self._check_obvious_errors(sql)
        errors.extend(obvious_errors)

        return ValidationResult(
            is_valid=len(errors) == 0,
            errors=errors,
            warnings=warnings,
            validator_name=self.name
        )

    def _check_balanced_parentheses(self, sql: str) -> str:
        """Verifica que los paréntesis estén balanceados."""
        count = 0
        in_string = False
        string_char = None

        for char in sql:
            # Track si estamos dentro de un string
            if char in ("'", '"') and not in_string:
                in_string = True
                string_char = char
            elif char == string_char and in_string:
                in_string = False
                string_char = None

            # Contar paréntesis solo fuera de strings
            if not in_string:
                if char == "(":
                    count += 1
                elif char == ")":
                    count -= 1

                if count < 0:
                    return "Paréntesis de cierre sin apertura correspondiente"

        if count != 0:
            return f"Paréntesis desbalanceados: {abs(count)} {'abierto(s)' if count > 0 else 'cerrado(s)'} extra"

        return ""

    def _check_balanced_quotes(self, sql: str) -> str:
        """Verifica que las comillas estén balanceadas."""
        # Contar comillas simples (excluyendo escapes '')
        single_quotes = sql.count("'") - sql.count("''") * 2
        if single_quotes % 2 != 0:
            return "Comillas simples desbalanceadas"

        # Contar comillas dobles
        double_quotes = sql.count('"')
        if double_quotes % 2 != 0:
            return "Comillas dobles desbalanceadas"

        return ""

    def _check_select_structure(self, sql: str) -> List[str]:
        """Verifica la estructura básica del SELECT."""
        errors = []
        sql_upper = sql.upper()

        # SELECT sin columnas
        if re.match(r"^\s*SELECT\s+FROM\b", sql_upper):
            errors.append("SELECT sin columnas especificadas")

        # SELECT * FROM sin tabla
        if re.match(r"^\s*SELECT\s+.*\s+FROM\s*;?\s*$", sql_upper):
            errors.append("FROM sin tabla especificada")

        # WHERE sin condición
        if re.search(r"\bWHERE\s*(;|\s*$)", sql_upper):
            errors.append("WHERE sin condición")

        # ORDER BY sin columna
        if re.search(r"\bORDER\s+BY\s*(;|\s*$)", sql_upper):
            errors.append("ORDER BY sin columna")

        # GROUP BY sin columna
        if re.search(r"\bGROUP\s+BY\s*(;|\s*$)", sql_upper):
            errors.append("GROUP BY sin columna")

        # JOIN sin ON
        if re.search(r"\bJOIN\s+\w+\s+(?!ON\b)", sql_upper):
            # Esto puede dar falsos positivos, así que solo es warning
            pass

        return errors

    def _check_obvious_errors(self, sql: str) -> List[str]:
        """Detecta errores obvios de sintaxis."""
        errors = []

        # Doble coma
        if re.search(r",\s*,", sql):
            errors.append("Doble coma detectada")

        # Operador incompleto
        if re.search(r"[=<>]\s*[=<>]\s*[=<>]", sql):
            errors.append("Operador de comparación malformado")

        # AND/OR al final
        if re.search(r"\b(AND|OR)\s*(;|\s*$)", sql.upper()):
            errors.append("AND/OR sin condición siguiente")

        return errors
