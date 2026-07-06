import json
import sqlite3
from pathlib import Path


def test_result_json_exists():
    """Verify that the result.json file exists at /app/result.json."""
    result_path = Path("/app/result.json")
    assert result_path.exists(), "File /app/result.json does not exist"


def test_result_json_format():
    """Verify result.json contains all required keys with integer values."""
    result_path = Path("/app/result.json")

    with open(result_path, 'r') as f:
        data = json.load(f)

    required_keys = ["categories", "products", "orders", "violations_fixed"]
    for key in required_keys:
        assert key in data, f"Missing required key: {key}"
        assert isinstance(data[key], int), f"Key {key} should be an integer"


def test_database_exists():
    """Verify that the database file exists at /app/store.db."""
    db_path = Path("/app/store.db")
    assert db_path.exists(), "Database file /app/store.db does not exist"


def test_foreign_keys_enabled():
    """Verify that foreign keys can be enabled without any violations."""
    conn = sqlite3.connect("/app/store.db")
    conn.execute("PRAGMA foreign_keys = ON")
    cursor = conn.cursor()

    cursor.execute("PRAGMA foreign_key_check")
    violations = cursor.fetchall()

    conn.close()

    assert len(violations) == 0, f"Foreign key violations found: {violations}"


def test_no_orphaned_products():
    """Verify that all products reference valid categories."""
    conn = sqlite3.connect("/app/store.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*) FROM products
        WHERE category_id NOT IN (SELECT id FROM categories)
    """)
    orphaned_count = cursor.fetchone()[0]

    conn.close()

    assert orphaned_count == 0, f"Found {orphaned_count} orphaned products"


def test_no_orphaned_orders():
    """Verify that all orders reference valid products."""
    conn = sqlite3.connect("/app/store.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*) FROM orders
        WHERE product_id NOT IN (SELECT id FROM products)
    """)
    orphaned_count = cursor.fetchone()[0]

    conn.close()

    assert orphaned_count == 0, f"Found {orphaned_count} orphaned orders"


def test_no_negative_prices():
    """Verify that no products have negative prices."""
    conn = sqlite3.connect("/app/store.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM products WHERE price < 0")
    negative_count = cursor.fetchone()[0]

    conn.close()

    assert negative_count == 0, f"Found {negative_count} products with negative prices"


def test_uncategorized_category_exists():
    """Verify that category 999 named 'Uncategorized' was created as per task requirements."""
    conn = sqlite3.connect("/app/store.db")
    cursor = conn.cursor()

    cursor.execute("SELECT name FROM categories WHERE id = 999")
    result = cursor.fetchone()

    conn.close()

    assert result is not None, \
        "Category with id=999 must exist (task requires creating 'Uncategorized' category)"

    assert result[0] == "Uncategorized", \
        f"Category 999 should be named 'Uncategorized', got '{result[0]}'"


def test_violations_fixed_is_reasonable():
    """Verify that violations_fixed count is reasonable and reflects actual work done."""
    result_path = Path("/app/result.json")

    with open(result_path, 'r') as f:
        data = json.load(f)

    violations_fixed = data["violations_fixed"]

    assert isinstance(violations_fixed, int), \
        f"violations_fixed should be an integer, got {type(violations_fixed)}"

    assert violations_fixed >= 0, \
        f"violations_fixed should be non-negative, got {violations_fixed}"

    # Since task says database "has data integrity issues", there should be violations
    assert violations_fixed > 0, \
        f"Database has integrity issues per task description, expected violations_fixed > 0, got {violations_fixed}"


def test_orphaned_products_reassigned_not_deleted():
    """Verify that orphaned products were reassigned to category 999, not deleted."""
    conn = sqlite3.connect("/app/store.db")
    cursor = conn.cursor()

    # Check that category 999 has products (proving reassignment, not deletion)
    cursor.execute("SELECT COUNT(*) FROM products WHERE category_id = 999")
    products_in_999 = cursor.fetchone()[0]

    conn.close()

    assert products_in_999 > 0, \
        "Category 999 must have products assigned to it (task requires reassigning orphaned products, not deleting them)"


def test_original_data_preserved():
    """Verify that original valid data was preserved and not recreated."""
    conn = sqlite3.connect("/app/store.db")
    cursor = conn.cursor()

    # Check that specific original categories exist
    cursor.execute("SELECT COUNT(*) FROM categories WHERE id IN (1, 2, 3, 4, 5)")
    original_categories = cursor.fetchone()[0]
    assert original_categories == 5, \
        f"Expected 5 original categories to be preserved, found {original_categories}"

    # Check that specific original products exist (valid ones should be preserved)
    cursor.execute("""
        SELECT COUNT(*) FROM products
        WHERE id IN (1, 2, 3, 4, 5, 6, 7, 8) AND price > 0
    """)
    original_products = cursor.fetchone()[0]
    assert original_products == 8, \
        f"Expected 8 original valid products to be preserved, found {original_products}"

    # Check that specific original orders exist
    cursor.execute("SELECT COUNT(*) FROM orders WHERE id IN (1, 2, 3, 4, 5, 6, 7, 8, 9, 10)")
    original_orders = cursor.fetchone()[0]
    assert original_orders == 10, \
        f"Expected 10 original valid orders to be preserved, found {original_orders}"

    # Verify specific product names are preserved (not recreated)
    cursor.execute("SELECT name FROM products WHERE id = 1")
    laptop_name = cursor.fetchone()
    assert laptop_name is not None and laptop_name[0] == "Laptop", \
        "Product id=1 should be named 'Laptop' (original data)"

    cursor.execute("SELECT name FROM products WHERE id = 3")
    book_name = cursor.fetchone()
    assert book_name is not None and book_name[0] == "Python Programming", \
        "Product id=3 should be named 'Python Programming' (original data)"

    conn.close()


def test_correct_record_counts():
    """Verify that the record counts in result.json match the actual database counts."""
    result_path = Path("/app/result.json")

    with open(result_path, 'r') as f:
        data = json.load(f)

    conn = sqlite3.connect("/app/store.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM categories")
    actual_categories = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM products")
    actual_products = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM orders")
    actual_orders = cursor.fetchone()[0]

    conn.close()

    assert data["categories"] == actual_categories, \
        f"Categories count mismatch: JSON has {data['categories']}, DB has {actual_categories}"

    assert data["products"] == actual_products, \
        f"Products count mismatch: JSON has {data['products']}, DB has {actual_products}"

    assert data["orders"] == actual_orders, \
        f"Orders count mismatch: JSON has {data['orders']}, DB has {actual_orders}"
