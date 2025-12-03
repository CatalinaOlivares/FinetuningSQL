"""
Generador de SQL usando Gemini API.
Usado como baseline para comparar con el modelo fine-tuned.
"""

import os
import time
import aiohttp
from typing import Optional

from app.core.interfaces import IGenerator
from app.core.types import GenerationResult, DatabaseSchema
from app.core.exceptions import SQLGenerationError, ConfigurationError


class GeminiGenerator(IGenerator):
    """
    Generador de SQL usando Google Gemini API.

    Tier gratuito:
    - 60 requests/minuto
    - 1500 requests/día
    """

    BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"
    DEFAULT_MODEL = "gemini-2.0-flash"

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = DEFAULT_MODEL,
        temperature: float = 0.1,
        max_tokens: int = 256,
    ):
        """
        Inicializa el generador de Gemini.

        Args:
            api_key: API key de Google AI. Si no se provee, usa GEMINI_API_KEY env var.
            model: Modelo a usar (default: gemini-2.0-flash)
            temperature: Temperatura para generación (0.0-1.0)
            max_tokens: Máximo de tokens a generar
        """
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ConfigurationError(
                "GEMINI_API_KEY no configurada. "
                "Configura la variable de entorno o pasa api_key al constructor."
            )

        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self._session: Optional[aiohttp.ClientSession] = None

    @property
    def name(self) -> str:
        return f"gemini-{self.model}"

    async def _get_session(self) -> aiohttp.ClientSession:
        """Obtiene o crea la sesión HTTP."""
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession()
        return self._session

    async def close(self):
        """Cierra la sesión HTTP."""
        if self._session and not self._session.closed:
            await self._session.close()

    def _build_prompt(self, question: str, schema: DatabaseSchema) -> str:
        """Construye el prompt para Gemini."""
        return f"""Eres un experto en SQL. Tu tarea es convertir preguntas en español a consultas SQL válidas.

{schema.to_prompt_string()}

REGLAS IMPORTANTES:
- Solo genera consultas SELECT (nunca DROP, DELETE, UPDATE, INSERT, ALTER, TRUNCATE)
- Usa los nombres exactos de tablas y columnas del schema
- Responde SOLO con el SQL, sin explicaciones, comentarios ni formato markdown
- No uses bloques de código (```)
- El SQL debe terminar con punto y coma (;)

PREGUNTA: {question}

SQL:"""

    async def generate(self, question: str, schema: DatabaseSchema) -> GenerationResult:
        """
        Genera SQL a partir de una pregunta usando Gemini API.

        Args:
            question: Pregunta en español
            schema: Esquema de la base de datos

        Returns:
            GenerationResult con el SQL generado
        """
        start_time = time.time()

        prompt = self._build_prompt(question, schema)

        url = f"{self.BASE_URL}/{self.model}:generateContent?key={self.api_key}"

        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": prompt}
                    ]
                }
            ],
            "generationConfig": {
                "temperature": self.temperature,
                "maxOutputTokens": self.max_tokens,
                "topP": 0.95,
                "topK": 40,
            },
            "safetySettings": [
                {
                    "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                    "threshold": "BLOCK_NONE"
                }
            ]
        }

        try:
            session = await self._get_session()

            async with session.post(
                url,
                json=payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                if response.status != 200:
                    error_text = await response.text()
                    raise SQLGenerationError(
                        f"Error de Gemini API ({response.status}): {error_text}",
                        question=question,
                        model=self.model
                    )

                data = await response.json()

        except aiohttp.ClientError as e:
            raise SQLGenerationError(
                f"Error de conexión a Gemini API: {str(e)}",
                question=question,
                model=self.model
            )

        # Extraer SQL de la respuesta
        try:
            raw_response = data["candidates"][0]["content"]["parts"][0]["text"]
            sql = self._extract_sql(raw_response)
        except (KeyError, IndexError) as e:
            raise SQLGenerationError(
                f"Respuesta inesperada de Gemini: {str(e)}",
                question=question,
                model=self.model
            )

        latency_ms = (time.time() - start_time) * 1000

        return GenerationResult(
            sql=sql,
            confidence=0.9,  # Gemini no proporciona confidence score
            model_used=self.name,
            latency_ms=latency_ms,
            raw_response=raw_response
        )

    def _extract_sql(self, response: str) -> str:
        """
        Extrae y limpia el SQL de la respuesta.

        Args:
            response: Respuesta raw de Gemini

        Returns:
            SQL limpio
        """
        sql = response.strip()

        # Remover bloques de código markdown si existen
        if sql.startswith("```sql"):
            sql = sql[6:]
        elif sql.startswith("```"):
            sql = sql[3:]

        if sql.endswith("```"):
            sql = sql[:-3]

        # Limpiar espacios y saltos de línea extra
        sql = sql.strip()

        # Asegurar que termina con punto y coma
        if sql and not sql.endswith(";"):
            sql += ";"

        return sql


# Factory function para crear el generador
def create_gemini_generator(**kwargs) -> GeminiGenerator:
    """Crea una instancia de GeminiGenerator con configuración."""
    return GeminiGenerator(**kwargs)
