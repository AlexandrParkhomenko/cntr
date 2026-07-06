"""Sample module with inefficient database queries (N+1 problem)."""
from sqlalchemy import text


def run_benchmark(conn):
    """Run benchmark workload with N+1 query pattern."""
    # Get all products
    result = conn.execute(text("SELECT id FROM products LIMIT 10"))
    product_ids = [row[0] for row in result]

    # N+1: Query each product individually
    products_data = []
    for pid in product_ids:
        product = conn.execute(
            text("SELECT name, price FROM products WHERE id = :id"),
            {"id": pid}
        ).fetchone()
        products_data.append(product)

    return products_data
