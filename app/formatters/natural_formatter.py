"""
Formateador de respuestas en lenguaje natural.
Convierte resultados SQL a respuestas legibles.
"""

from typing import Any, Dict, List

from app.core.interfaces import IFormatter
from app.core.types import ExecutionResult, FormattedResponse


class NaturalFormatter(IFormatter):
    """
    Formateador que genera respuestas en lenguaje natural.

    Detecta el tipo de consulta y genera un resumen apropiado:
    - Conteos: "Hay X elementos"
    - Agregaciones: "El total/promedio es X"
    - Listas: "Se encontraron X resultados"
    - Valores únicos: "El resultado es X"
    """

    def format(
        self,
        question: str,
        sql: str,
        result: ExecutionResult
    ) -> FormattedResponse:
        """
        Formatea el resultado para presentación al usuario.

        Args:
            question: Pregunta original
            sql: SQL ejecutado
            result: Resultado de la ejecución

        Returns:
            FormattedResponse con resumen y datos
        """
        if not result.success:
            return FormattedResponse(
                summary=f"Error al ejecutar la consulta: {result.error}",
                data=[],
                visualization_type="error",
                sql_executed=sql
            )

        if not result.data:
            return FormattedResponse(
                summary="No se encontraron resultados para tu consulta.",
                data=[],
                visualization_type="empty",
                sql_executed=sql
            )

        # Detectar tipo de resultado y generar resumen
        summary = self._generate_summary(question, result)
        viz_type = self._detect_visualization_type(result)

        return FormattedResponse(
            summary=summary,
            data=result.data,
            visualization_type=viz_type,
            sql_executed=sql
        )

    def _generate_summary(self, question: str, result: ExecutionResult) -> str:
        """Genera un resumen en lenguaje natural."""
        data = result.data
        columns = result.columns
        row_count = result.row_count

        # Caso 1: Valor único (COUNT, SUM, AVG, etc.)
        if row_count == 1 and len(columns) == 1:
            value = data[0][columns[0]]
            col_lower = columns[0].lower()

            if "count" in col_lower:
                return f"El total es **{value}**."
            elif "sum" in col_lower or "total" in col_lower:
                return f"La suma total es **{self._format_number(value)}**."
            elif "avg" in col_lower or "promedio" in col_lower:
                return f"El promedio es **{self._format_number(value)}**."
            elif "min" in col_lower:
                return f"El valor mínimo es **{self._format_number(value)}**."
            elif "max" in col_lower:
                return f"El valor máximo es **{self._format_number(value)}**."
            else:
                return f"El resultado es **{value}**."

        # Caso 2: Una fila con múltiples columnas
        if row_count == 1:
            return self._summarize_single_row(data[0], columns)

        # Caso 3: Múltiples filas
        return self._summarize_multiple_rows(data, columns, row_count)

    def _summarize_single_row(self, row: Dict[str, Any], columns: List[str]) -> str:
        """Resume una única fila de resultados."""
        parts = []

        for col in columns[:5]:  # Máximo 5 columnas en el resumen
            value = row[col]
            col_display = col.replace("_", " ").title()

            if isinstance(value, (int, float)):
                parts.append(f"{col_display}: **{self._format_number(value)}**")
            else:
                parts.append(f"{col_display}: **{value}**")

        return "Resultado encontrado: " + ", ".join(parts) + "."

    def _summarize_multiple_rows(
        self,
        data: List[Dict[str, Any]],
        columns: List[str],
        row_count: int
    ) -> str:
        """Resume múltiples filas de resultados."""
        summary = f"Se encontraron **{row_count}** resultados."

        # Si hay pocos resultados, mostrar un preview
        if row_count <= 5 and len(columns) <= 3:
            preview_items = []
            for row in data[:5]:
                # Usar la primera columna no-id como display
                display_col = next(
                    (c for c in columns if "id" not in c.lower()),
                    columns[0]
                )
                preview_items.append(str(row[display_col]))

            if preview_items:
                summary += f" Incluyendo: {', '.join(preview_items)}."

        return summary

    def _detect_visualization_type(self, result: ExecutionResult) -> str:
        """Detecta el mejor tipo de visualización para los datos."""
        row_count = result.row_count
        columns = result.columns

        # Valor único
        if row_count == 1 and len(columns) == 1:
            return "single_value"

        # Datos agregados (para posible gráfico)
        if row_count > 1 and len(columns) == 2:
            # Podría ser un gráfico de barras
            first_col_type = type(result.data[0][columns[0]])
            second_col_type = type(result.data[0][columns[1]])

            if first_col_type == str and second_col_type in (int, float):
                return "bar_chart"

        # Tabla por defecto
        return "table"

    def _format_number(self, value: Any) -> str:
        """Formatea un número para presentación."""
        if value is None:
            return "N/A"

        if isinstance(value, float):
            # Formatear con 2 decimales si tiene decimales
            if value == int(value):
                return f"{int(value):,}"
            return f"{value:,.2f}"

        if isinstance(value, int):
            return f"{value:,}"

        return str(value)
