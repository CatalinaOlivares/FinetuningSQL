#!/usr/bin/env python3
"""
Script para verificar que la base de datos TechStore está funcionando correctamente.
Ejecuta consultas de prueba y muestra estadísticas de los datos.
"""

import os
import sys
from datetime import datetime

try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
except ImportError:
    print("Error: psycopg2 no está instalado.")
    print("Instala con: pip install psycopg2-binary")
    sys.exit(1)

# Configuración de conexión (usa variables de entorno o valores por defecto)
DB_CONFIG = {
    "host": os.getenv("POSTGRES_HOST", "localhost"),
    "port": os.getenv("POSTGRES_PORT", "5432"),
    "database": os.getenv("POSTGRES_DB", "techstore"),
    "user": os.getenv("POSTGRES_USER", "techstore"),
    "password": os.getenv("POSTGRES_PASSWORD", "techstore123"),
}


def connect_to_db():
    """Establece conexión con la base de datos."""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except psycopg2.Error as e:
        print(f"Error conectando a la base de datos: {e}")
        sys.exit(1)


def run_query(cursor, query, description):
    """Ejecuta una consulta y muestra los resultados."""
    print(f"\n{'='*60}")
    print(f"📊 {description}")
    print(f"{'='*60}")
    print(f"SQL: {query}")
    print("-" * 60)

    try:
        cursor.execute(query)
        results = cursor.fetchall()

        if results:
            # Mostrar encabezados
            headers = [desc[0] for desc in cursor.description]
            print(" | ".join(f"{h:>15}" for h in headers))
            print("-" * (17 * len(headers)))

            # Mostrar resultados
            for row in results[:10]:  # Limitar a 10 filas
                values = [str(v)[:15] if v is not None else "NULL" for v in row]
                print(" | ".join(f"{v:>15}" for v in values))

            if len(results) > 10:
                print(f"... y {len(results) - 10} filas más")
        else:
            print("Sin resultados")

        return True
    except psycopg2.Error as e:
        print(f"❌ Error: {e}")
        return False


def main():
    """Función principal que verifica la base de datos."""
    print("\n" + "=" * 60)
    print("🔍 VERIFICACIÓN DE BASE DE DATOS TECHSTORE")
    print("=" * 60)
    print(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Host: {DB_CONFIG['host']}:{DB_CONFIG['port']}")
    print(f"Base de datos: {DB_CONFIG['database']}")

    conn = connect_to_db()
    cursor = conn.cursor(cursor_factory=RealDictCursor)

    print("\n✅ Conexión establecida correctamente")

    # Consultas de verificación
    queries = [
        # Conteos básicos
        ("SELECT COUNT(*) as total_categorias FROM categories", "Total de categorías"),
        ("SELECT COUNT(*) as total_productos FROM products", "Total de productos"),
        ("SELECT COUNT(*) as total_clientes FROM customers", "Total de clientes"),
        ("SELECT COUNT(*) as total_ordenes FROM orders", "Total de órdenes"),

        # Estadísticas de productos
        ("""
            SELECT
                c.name as categoria,
                COUNT(p.id) as productos,
                ROUND(AVG(p.price)::numeric, 2) as precio_promedio
            FROM categories c
            LEFT JOIN products p ON c.id = p.category_id
            GROUP BY c.id, c.name
            ORDER BY productos DESC
        """, "Productos por categoría"),

        # Distribución de clientes por país
        ("""
            SELECT country as pais, COUNT(*) as clientes
            FROM customers
            GROUP BY country
            ORDER BY clientes DESC
        """, "Clientes por país"),

        # Estadísticas de órdenes
        ("""
            SELECT
                status as estado,
                COUNT(*) as cantidad,
                ROUND(SUM(total)::numeric, 2) as total_ventas
            FROM orders
            GROUP BY status
            ORDER BY cantidad DESC
        """, "Órdenes por estado"),

        # Ventas por mes
        ("""
            SELECT
                TO_CHAR(created_at, 'YYYY-MM') as mes,
                COUNT(*) as ordenes,
                ROUND(SUM(total)::numeric, 2) as total_ventas
            FROM orders
            GROUP BY TO_CHAR(created_at, 'YYYY-MM')
            ORDER BY mes
        """, "Ventas por mes"),

        # Top 5 productos más vendidos
        ("""
            SELECT
                p.name as producto,
                SUM(o.quantity) as unidades_vendidas,
                ROUND(SUM(o.total)::numeric, 2) as total_ventas
            FROM orders o
            JOIN products p ON o.product_id = p.id
            GROUP BY p.id, p.name
            ORDER BY unidades_vendidas DESC
            LIMIT 5
        """, "Top 5 productos más vendidos"),

        # Top 5 clientes con más compras
        ("""
            SELECT
                c.name as cliente,
                c.country as pais,
                COUNT(o.id) as ordenes,
                ROUND(SUM(o.total)::numeric, 2) as total_gastado
            FROM customers c
            JOIN orders o ON c.id = o.customer_id
            GROUP BY c.id, c.name, c.country
            ORDER BY total_gastado DESC
            LIMIT 5
        """, "Top 5 clientes por gasto"),
    ]

    success_count = 0
    for query, description in queries:
        if run_query(cursor, query.strip(), description):
            success_count += 1

    # Resumen final
    print("\n" + "=" * 60)
    print("📋 RESUMEN DE VERIFICACIÓN")
    print("=" * 60)
    print(f"Consultas ejecutadas: {len(queries)}")
    print(f"Consultas exitosas: {success_count}")
    print(f"Consultas fallidas: {len(queries) - success_count}")

    if success_count == len(queries):
        print("\n✅ ¡Base de datos verificada correctamente!")
        print("La base de datos está lista para el proyecto de Fine-tuning.")
    else:
        print("\n⚠️ Algunas consultas fallaron. Revisa los errores arriba.")

    cursor.close()
    conn.close()


if __name__ == "__main__":
    main()
