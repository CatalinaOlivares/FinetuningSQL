"""
Ejecutor de SQL para PostgreSQL.
Ejecuta consultas de forma segura con timeout y límites.
"""

import os
import time
import asyncio
from typing import Any, Dict, List, Optional

import asyncpg
from asyncpg import Pool, Connection

from app.core.interfaces import IExecutor
from app.core.types import ExecutionResult
from app.core.exceptions import SQLExecutionError, DatabaseConnectionError


class PostgresExecutor(IExecutor):
    """
    Ejecutor de SQL para PostgreSQL usando asyncpg.

    Características:
    - Pool de conexiones para eficiencia
    - Timeout configurable por consulta
    - Límite de filas para evitar resultados enormes
    - Solo lectura (SET TRANSACTION READ ONLY)
    """

    def __init__(
        self,
        host: Optional[str] = None,
        port: Optional[int] = None,
        database: Optional[str] = None,
        user: Optional[str] = None,
        password: Optional[str] = None,
        min_pool_size: int = 2,
        max_pool_size: int = 10,
    ):
        """
        Inicializa el ejecutor de PostgreSQL.

        Args:
            host: Host de la BD (default: POSTGRES_HOST o localhost)
            port: Puerto de la BD (default: POSTGRES_PORT o 5434)
            database: Nombre de la BD (default: POSTGRES_DB o techstore)
            user: Usuario (default: POSTGRES_USER o techstore)
            password: Contraseña (default: POSTGRES_PASSWORD o techstore123)
            min_pool_size: Mínimo de conexiones en el pool
            max_pool_size: Máximo de conexiones en el pool
        """
        self.host = host or os.getenv("POSTGRES_HOST", "localhost")
        self.port = port or int(os.getenv("POSTGRES_PORT", "5434"))
        self.database = database or os.getenv("POSTGRES_DB", "techstore")
        self.user = user or os.getenv("POSTGRES_USER", "techstore")
        self.password = password or os.getenv("POSTGRES_PASSWORD", "techstore123")
        self.min_pool_size = min_pool_size
        self.max_pool_size = max_pool_size

        self._pool: Optional[Pool] = None

    async def _get_pool(self) -> Pool:
        """Obtiene o crea el pool de conexiones."""
        if self._pool is None:
            try:
                self._pool = await asyncpg.create_pool(
                    host=self.host,
                    port=self.port,
                    database=self.database,
                    user=self.user,
                    password=self.password,
                    min_size=self.min_pool_size,
                    max_size=self.max_pool_size,
                    command_timeout=60,
                )
            except Exception as e:
                raise DatabaseConnectionError(
                    f"Error conectando a PostgreSQL: {str(e)}"
                )

        return self._pool

    async def close(self):
        """Cierra el pool de conexiones."""
        if self._pool:
            await self._pool.close()
            self._pool = None

    async def test_connection(self) -> bool:
        """Verifica la conexión a la base de datos."""
        try:
            pool = await self._get_pool()
            async with pool.acquire() as conn:
                await conn.fetchval("SELECT 1")
            return True
        except Exception:
            return False

    async def execute(
        self,
        sql: str,
        timeout_seconds: float = 5.0,
        max_rows: int = 1000
    ) -> ExecutionResult:
        """
        Ejecuta el SQL en PostgreSQL.

        Args:
            sql: Consulta SQL a ejecutar
            timeout_seconds: Tiempo máximo de ejecución
            max_rows: Máximo de filas a retornar

        Returns:
            ExecutionResult con los datos o error
        """
        start_time = time.time()

        try:
            pool = await self._get_pool()

            async with pool.acquire() as conn:
                # Configurar transacción como solo lectura
                async with conn.transaction(readonly=True):
                    # Agregar LIMIT si no tiene y no es un count
                    sql_with_limit = self._add_limit_if_needed(sql, max_rows)

                    # Ejecutar con timeout
                    try:
                        rows = await asyncio.wait_for(
                            conn.fetch(sql_with_limit),
                            timeout=timeout_seconds
                        )
                    except asyncio.TimeoutError:
                        raise SQLExecutionError(
                            f"Timeout después de {timeout_seconds} segundos",
                            sql=sql
                        )

            execution_time_ms = (time.time() - start_time) * 1000

            # Convertir rows a lista de diccionarios
            if rows:
                columns = list(rows[0].keys())
                data = [dict(row) for row in rows]
            else:
                columns = []
                data = []

            # Convertir tipos especiales a serializables
            data = self._serialize_data(data)

            return ExecutionResult(
                success=True,
                data=data,
                columns=columns,
                row_count=len(data),
                execution_time_ms=execution_time_ms
            )

        except SQLExecutionError:
            raise
        except asyncpg.PostgresError as e:
            raise SQLExecutionError(
                f"Error de PostgreSQL: {str(e)}",
                sql=sql,
                db_error=str(e)
            )
        except Exception as e:
            raise SQLExecutionError(
                f"Error ejecutando SQL: {str(e)}",
                sql=sql
            )

    def _add_limit_if_needed(self, sql: str, max_rows: int) -> str:
        """Agrega LIMIT si la consulta no lo tiene."""
        sql_upper = sql.upper()

        # No agregar LIMIT si ya tiene uno
        if "LIMIT" in sql_upper:
            return sql

        # No agregar LIMIT a COUNT(*) simple
        if sql_upper.strip().startswith("SELECT COUNT("):
            return sql

        # Remover punto y coma final si existe
        sql = sql.rstrip().rstrip(";")

        return f"{sql} LIMIT {max_rows}"

    def _serialize_data(self, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Convierte tipos especiales a formatos serializables."""
        import decimal
        from datetime import datetime, date, time as dt_time, timedelta

        serialized = []
        for row in data:
            new_row = {}
            for key, value in row.items():
                if isinstance(value, decimal.Decimal):
                    new_row[key] = float(value)
                elif isinstance(value, datetime):
                    new_row[key] = value.isoformat()
                elif isinstance(value, date):
                    new_row[key] = value.isoformat()
                elif isinstance(value, dt_time):
                    new_row[key] = value.isoformat()
                elif isinstance(value, timedelta):
                    new_row[key] = str(value)
                elif isinstance(value, (list, tuple)):
                    new_row[key] = list(value)
                else:
                    new_row[key] = value
            serialized.append(new_row)

        return serialized


# Factory function
def create_postgres_executor(**kwargs) -> PostgresExecutor:
    """Crea una instancia de PostgresExecutor."""
    return PostgresExecutor(**kwargs)
