#!/bin/bash
# Script para iniciar el frontend Streamlit

# Cargar variables de entorno
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

# Configuración por defecto
PORT=${STREAMLIT_PORT:-8502}
API_URL=${API_URL:-http://localhost:8000}

echo "🎨 Iniciando Frontend Streamlit..."
echo "   Puerto: $PORT"
echo "   API URL: $API_URL"
echo ""

# Ejecutar Streamlit
cd "$(dirname "$0")/.."
streamlit run frontend/app.py --server.port $PORT --server.address 0.0.0.0
