#!/bin/bash

DATABASE_FILE="/app/store.db"
UNCAT_ID=999
UNCAT_NAME="Uncategorized"
TEMP_CHECK_FILE="/tmp/fk_check.txt"

total_violations=0

CREATE_UNCAT="INSERT OR IGNORE INTO categories (id, name) VALUES ($UNCAT_ID, '$UNCAT_NAME');"
CHECK_BAD_CATS="SELECT COUNT(*) FROM products WHERE category_id NOT IN (SELECT id FROM categories);"
FIX_BAD_CATS="UPDATE products SET category_id = $UNCAT_ID WHERE category_id NOT IN (SELECT id FROM categories);"
CHECK_NEG_PRICE="SELECT COUNT(*) FROM products WHERE price < 0;"
DEL_ORDERS_NEG="DELETE FROM orders WHERE product_id IN (SELECT id FROM products WHERE price < 0);"
DEL_PRODS_NEG="DELETE FROM products WHERE price < 0;"
CHECK_ORPH_ORDS="SELECT COUNT(*) FROM orders WHERE product_id NOT IN (SELECT id FROM products);"
DEL_ORPH_ORDS="DELETE FROM orders WHERE product_id NOT IN (SELECT id FROM products);"
CHECK_FK="PRAGMA foreign_keys = ON; PRAGMA foreign_key_check;"
COUNT_CATS="SELECT COUNT(*) FROM categories;"
COUNT_PRODS="SELECT COUNT(*) FROM products;"
COUNT_ORDS="SELECT COUNT(*) FROM orders;"

execQuery() {
    sqlite3 $DATABASE_FILE "$1"
}

execQuery "$CREATE_UNCAT"

products_bad_cat=$(execQuery "$CHECK_BAD_CATS")
total_violations=$((total_violations + products_bad_cat))

execQuery "$FIX_BAD_CATS"

prods_neg_price=$(execQuery "$CHECK_NEG_PRICE")
total_violations=$((total_violations + prods_neg_price))

execQuery "$DEL_ORDERS_NEG"

execQuery "$DEL_PRODS_NEG"

orders_orphaned=$(execQuery "$CHECK_ORPH_ORDS")
total_violations=$((total_violations + orders_orphaned))

execQuery "$DEL_ORPH_ORDS"

execQuery "$CHECK_FK" > $TEMP_CHECK_FILE

if [ -s $TEMP_CHECK_FILE ]; then
    cat $TEMP_CHECK_FILE
    exit 1
fi

total_categories=$(execQuery "$COUNT_CATS")
total_products=$(execQuery "$COUNT_PRODS")
total_orders=$(execQuery "$COUNT_ORDS")

cat > /app/result.json <<EOF
{
  "categories": $total_categories,
  "products": $total_products,
  "orders": $total_orders,
  "violations_fixed": $total_violations
}
EOF
