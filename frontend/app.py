"""
Frontend Streamlit para el sistema Text-to-SQL.
Interface amigable para consultar la base de datos TechStore.
"""

import os
import requests
import streamlit as st
import pandas as pd
from typing import Optional


# ============================================
# Configuración
# ============================================

API_URL = os.getenv("API_URL", "http://localhost:8000")

# Configuración de la página
st.set_page_config(
    page_title="TechStore SQL Assistant",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personalizado
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sql-box {
        background-color: #f0f2f6;
        border-radius: 5px;
        padding: 1rem;
        font-family: monospace;
        font-size: 0.9rem;
    }
    .metric-card {
        background-color: #ffffff;
        border-radius: 10px;
        padding: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .success-message {
        color: #28a745;
        font-weight: bold;
    }
    .error-message {
        color: #dc3545;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)


# ============================================
# Funciones de API
# ============================================

def check_api_health() -> Optional[dict]:
    """Verifica si la API está disponible."""
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        if response.status_code == 200:
            return response.json()
        return None
    except requests.exceptions.RequestException:
        return None


def query_api(question: str, max_rows: int = 100) -> dict:
    """Envía una pregunta a la API."""
    try:
        response = requests.post(
            f"{API_URL}/query",
            json={
                "question": question,
                "include_sql": True,
                "max_rows": max_rows
            },
            timeout=30
        )
        return response.json()
    except requests.exceptions.RequestException as e:
        return {
            "status": "error",
            "error": f"Error de conexión: {str(e)}"
        }


def get_examples() -> list:
    """Obtiene ejemplos de preguntas."""
    try:
        response = requests.get(f"{API_URL}/examples", timeout=5)
        if response.status_code == 200:
            return response.json().get("examples", [])
        return []
    except requests.exceptions.RequestException:
        return []


def get_schema() -> dict:
    """Obtiene el schema de la BD."""
    try:
        response = requests.get(f"{API_URL}/schema", timeout=5)
        if response.status_code == 200:
            return response.json()
        return {}
    except requests.exceptions.RequestException:
        return {}


# ============================================
# Sidebar
# ============================================

with st.sidebar:
    st.image("https://via.placeholder.com/150x50?text=TechStore", width=150)
    st.markdown("---")

    # Estado de la API
    st.subheader("📡 Estado del Sistema")
    health = check_api_health()

    if health:
        st.success("✓ API conectada")
        st.caption(f"Generador: {health.get('generator', 'N/A')}")
        st.caption(f"BD conectada: {'✓' if health.get('database_connected') else '✗'}")
    else:
        st.error("✗ API no disponible")
        st.caption("Verifica que el servidor esté corriendo")

    st.markdown("---")

    # Schema de la BD
    st.subheader("📊 Schema de la BD")
    schema = get_schema()

    if schema:
        for table, columns in schema.get("tables", {}).items():
            with st.expander(f"📁 {table}"):
                for col in columns:
                    st.caption(f"• {col}")
    else:
        st.caption("No se pudo cargar el schema")

    st.markdown("---")

    # Configuración
    st.subheader("⚙️ Configuración")
    max_rows = st.slider("Máximo de filas", 10, 500, 100)
    show_sql = st.checkbox("Mostrar SQL generado", value=True)

    st.markdown("---")
    st.caption("Desarrollado con ❤️ usando Streamlit")


# ============================================
# Main Content
# ============================================

# Header
st.markdown('<p class="main-header">🛒 TechStore SQL Assistant</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Consulta tu base de datos usando lenguaje natural</p>', unsafe_allow_html=True)

# Input de pregunta
col1, col2 = st.columns([5, 1])

with col1:
    question = st.text_input(
        "Escribe tu pregunta:",
        placeholder="Ej: ¿Cuántos productos hay en total?",
        key="question_input"
    )

with col2:
    st.write("")  # Espaciador
    st.write("")  # Espaciador
    submit_button = st.button("🔍 Consultar", type="primary", use_container_width=True)

# Ejemplos
st.markdown("---")
st.subheader("💡 Ejemplos de preguntas")

examples = get_examples()
if examples:
    cols = st.columns(4)
    for i, example in enumerate(examples[:8]):
        with cols[i % 4]:
            if st.button(
                example["question"][:40] + "..." if len(example["question"]) > 40 else example["question"],
                key=f"example_{i}",
                help=example["question"]
            ):
                # Actualizar el input con el ejemplo
                st.session_state.question_input = example["question"]
                st.rerun()

st.markdown("---")

# Procesar consulta
if submit_button and question:
    with st.spinner("🔄 Procesando tu consulta..."):
        result = query_api(question, max_rows)

    # Mostrar resultado
    if result.get("status") == "success":
        st.markdown("### ✅ Resultado")

        # Resumen
        if result.get("result"):
            summary = result["result"].get("summary", "")
            st.markdown(f"**{summary}**")

            # SQL generado
            if show_sql and result.get("sql"):
                with st.expander("🔍 Ver SQL generado"):
                    st.code(result["sql"], language="sql")

            # Datos
            data = result["result"].get("data", [])
            if data:
                df = pd.DataFrame(data)

                # Determinar tipo de visualización
                viz_type = result["result"].get("visualization_type", "table")

                if viz_type == "single_value":
                    # Mostrar como métrica grande
                    col1, col2, col3 = st.columns([1, 2, 1])
                    with col2:
                        value = list(data[0].values())[0]
                        label = list(data[0].keys())[0]
                        st.metric(label=label, value=value)

                elif viz_type == "bar_chart" and len(df.columns) == 2:
                    # Mostrar como gráfico de barras
                    st.bar_chart(df.set_index(df.columns[0]))
                    with st.expander("Ver datos"):
                        st.dataframe(df, use_container_width=True)

                else:
                    # Mostrar como tabla
                    st.dataframe(df, use_container_width=True)

            # Métricas de rendimiento
            st.caption(f"⏱️ Tiempo de procesamiento: {result.get('processing_time_ms', 0):.0f} ms")

    else:
        # Error
        st.error(f"❌ {result.get('error', 'Error desconocido')}")

        if result.get("sql"):
            with st.expander("Ver SQL que falló"):
                st.code(result["sql"], language="sql")

elif submit_button:
    st.warning("⚠️ Por favor, escribe una pregunta")


# ============================================
# Footer con estadísticas
# ============================================

st.markdown("---")

# Estadísticas rápidas
if health and health.get("database_connected"):
    st.subheader("📈 Estadísticas rápidas")

    # Hacer algunas consultas para mostrar stats
    col1, col2, col3, col4 = st.columns(4)

    # Estas llamadas podrían cachearse en producción
    with col1:
        result = query_api("¿Cuántos productos hay?")
        if result.get("status") == "success" and result.get("result", {}).get("data"):
            value = list(result["result"]["data"][0].values())[0]
            st.metric("Productos", value)

    with col2:
        result = query_api("¿Cuántos clientes hay?")
        if result.get("status") == "success" and result.get("result", {}).get("data"):
            value = list(result["result"]["data"][0].values())[0]
            st.metric("Clientes", value)

    with col3:
        result = query_api("¿Cuántas órdenes hay?")
        if result.get("status") == "success" and result.get("result", {}).get("data"):
            value = list(result["result"]["data"][0].values())[0]
            st.metric("Órdenes", value)

    with col4:
        result = query_api("¿Cuántas categorías hay?")
        if result.get("status") == "success" and result.get("result", {}).get("data"):
            value = list(result["result"]["data"][0].values())[0]
            st.metric("Categorías", value)
