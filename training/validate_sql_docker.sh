#!/bin/bash
# Script para validar SQLs usando Docker

ERRORS=0
VALID=0
TOTAL=0

# Colores
RED='\033[0;31m'
GREEN='\033[0;32m'
NC='\033[0m' # No Color

echo "=============================================="
echo "VALIDACIÓN DE SQL DEL DATASET"
echo "=============================================="
echo ""

# Función para validar un SQL
validate_sql() {
    local sql="$1"
    local result

    # Escapar comillas simples para psql
    sql_escaped=$(echo "$sql" | sed "s/'/''/g")

    # Intentar EXPLAIN del SQL
    result=$(docker exec techstore_db psql -U techstore -d techstore -c "EXPLAIN $sql" 2>&1)

    if [ $? -eq 0 ]; then
        return 0
    else
        echo "$result"
        return 1
    fi
}

# Validar algunos SQLs de muestra de cada archivo
echo "Validando muestras de cada categoría..."
echo ""

# SELECT BASIC - muestra
echo "=== SELECT BASIC ==="
sqls=(
    "SELECT * FROM products;"
    "SELECT name, price FROM products;"
    "SELECT DISTINCT country FROM customers;"
)
for sql in "${sqls[@]}"; do
    if validate_sql "$sql" > /dev/null 2>&1; then
        echo -e "${GREEN}✓${NC} $sql"
        ((VALID++))
    else
        echo -e "${RED}✗${NC} $sql"
        ((ERRORS++))
    fi
    ((TOTAL++))
done

echo ""
echo "=== WHERE FILTERS ==="
sqls=(
    "SELECT * FROM products WHERE price > 500;"
    "SELECT * FROM customers WHERE country = 'Chile';"
    "SELECT * FROM products WHERE name LIKE '%iPhone%';"
)
for sql in "${sqls[@]}"; do
    if validate_sql "$sql" > /dev/null 2>&1; then
        echo -e "${GREEN}✓${NC} $sql"
        ((VALID++))
    else
        echo -e "${RED}✗${NC} $sql"
        ((ERRORS++))
    fi
    ((TOTAL++))
done

echo ""
echo "=== AGGREGATIONS ==="
sqls=(
    "SELECT COUNT(*) FROM products;"
    "SELECT AVG(price) FROM products;"
    "SELECT category_id, SUM(stock) FROM products GROUP BY category_id;"
)
for sql in "${sqls[@]}"; do
    if validate_sql "$sql" > /dev/null 2>&1; then
        echo -e "${GREEN}✓${NC} $sql"
        ((VALID++))
    else
        echo -e "${RED}✗${NC} $sql"
        ((ERRORS++))
    fi
    ((TOTAL++))
done

echo ""
echo "=== JOINS ==="
sqls=(
    "SELECT p.name, c.name as category FROM products p JOIN categories c ON p.category_id = c.id;"
    "SELECT c.name, COUNT(o.id) FROM customers c LEFT JOIN orders o ON c.id = o.customer_id GROUP BY c.id, c.name;"
)
for sql in "${sqls[@]}"; do
    if validate_sql "$sql" > /dev/null 2>&1; then
        echo -e "${GREEN}✓${NC} ${sql:0:60}..."
        ((VALID++))
    else
        echo -e "${RED}✗${NC} ${sql:0:60}..."
        ((ERRORS++))
    fi
    ((TOTAL++))
done

echo ""
echo "=== GROUP BY ==="
sqls=(
    "SELECT country, COUNT(*) FROM customers GROUP BY country;"
    "SELECT category_id, AVG(price) FROM products GROUP BY category_id HAVING AVG(price) > 100;"
)
for sql in "${sqls[@]}"; do
    if validate_sql "$sql" > /dev/null 2>&1; then
        echo -e "${GREEN}✓${NC} ${sql:0:60}..."
        ((VALID++))
    else
        echo -e "${RED}✗${NC} ${sql:0:60}..."
        ((ERRORS++))
    fi
    ((TOTAL++))
done

echo ""
echo "=== COMPLEX (Subqueries) ==="
sqls=(
    "SELECT name, price FROM products WHERE price > (SELECT AVG(price) FROM products);"
    "SELECT * FROM products WHERE id NOT IN (SELECT DISTINCT product_id FROM orders);"
)
for sql in "${sqls[@]}"; do
    if validate_sql "$sql" > /dev/null 2>&1; then
        echo -e "${GREEN}✓${NC} ${sql:0:60}..."
        ((VALID++))
    else
        echo -e "${RED}✗${NC} ${sql:0:60}..."
        ((ERRORS++))
    fi
    ((TOTAL++))
done

echo ""
echo "=============================================="
echo "RESUMEN"
echo "=============================================="
echo "Total validados: $TOTAL"
echo -e "Válidos: ${GREEN}$VALID${NC}"
echo -e "Errores: ${RED}$ERRORS${NC}"
echo ""

if [ $ERRORS -eq 0 ]; then
    echo -e "${GREEN}✓ Todas las muestras de SQL son válidas!${NC}"
else
    echo -e "${RED}⚠ Hay $ERRORS SQLs con errores${NC}"
fi
