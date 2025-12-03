#!/bin/bash
# Script para iniciar la API

# Cargar variables de entorno
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

# Configuración por defecto
HOST=${API_HOST:-0.0.0.0}
PORT=${API_PORT:-8000}

echo "🚀 Iniciando API Text-to-SQL..."
echo "   Host: $HOST"
echo "   Puerto: $PORT"
echo "   Docs: http://localhost:$PORT/docs"
echo ""

# Ejecutar con uvicorn
cd "$(dirname "$0")/.."
python3 -m uvicorn api.main:app --host $HOST --port $PORT --reload
