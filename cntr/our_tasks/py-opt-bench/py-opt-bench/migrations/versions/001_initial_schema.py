"""Initial schema with test data

Revision ID: 001
Revises:
Create Date: 2025-01-15 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create products table
    op.execute("""
        CREATE TABLE products (
            id SERIAL PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            category VARCHAR(100),
            price DECIMAL(10, 2),
            stock_quantity INTEGER DEFAULT 0
        )
    """)

    # Create orders table
    op.execute("""
        CREATE TABLE orders (
            id SERIAL PRIMARY KEY,
            product_id INTEGER REFERENCES products(id),
            quantity INTEGER,
            order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            customer_name VARCHAR(255)
        )
    """)

    # Seed data - products
    op.execute("""
        INSERT INTO products (name, category, price, stock_quantity) VALUES
        ('Laptop Pro', 'Electronics', 1299.99, 50),
        ('Mouse Wireless', 'Electronics', 29.99, 200),
        ('Keyboard Mechanical', 'Electronics', 89.99, 150),
        ('Monitor 27in', 'Electronics', 349.99, 75),
        ('Desk Chair', 'Furniture', 199.99, 100),
        ('Standing Desk', 'Furniture', 499.99, 30),
        ('Python Book', 'Books', 49.99, 500),
        ('Coffee Mug', 'Office', 12.99, 1000),
        ('Notebook Set', 'Office', 19.99, 800),
        ('Webcam HD', 'Electronics', 79.99, 120)
    """)

    # Seed data - orders (create 100 orders)
    op.execute("""
        INSERT INTO orders (product_id, quantity, customer_name, order_date)
        SELECT
            (random() * 9 + 1)::integer,
            (random() * 5 + 1)::integer,
            'Customer ' || generate_series,
            CURRENT_TIMESTAMP - (random() * interval '30 days')
        FROM generate_series(1, 100)
    """)


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS orders")
    op.execute("DROP TABLE IF EXISTS products")
