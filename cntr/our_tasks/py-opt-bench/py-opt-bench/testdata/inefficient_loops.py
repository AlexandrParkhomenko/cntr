"""Sample module with inefficient loop patterns."""
from sqlalchemy import text


def run_benchmark(conn):
    """Run benchmark with inefficient string concatenation in loop."""
    # Get orders
    result = conn.execute(text("SELECT customer_name, quantity FROM orders LIMIT 50"))
    rows = result.fetchall()

    # Inefficient: string concatenation in loop
    report = ""
    for customer, qty in rows:
        report += f"{customer}: {qty}\n"

    # Inefficient: repeated list membership checks
    unique_customers = []
    for customer, _ in rows:
        if customer not in unique_customers:
            unique_customers.append(customer)

    return len(report), len(unique_customers)
