PRAGMA foreign_keys = OFF;

CREATE TABLE categories (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE products (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    category_id INTEGER NOT NULL,
    price REAL NOT NULL,
    FOREIGN KEY (category_id) REFERENCES categories(id)
);

CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    order_date TEXT NOT NULL,
    FOREIGN KEY (product_id) REFERENCES products(id)
);

INSERT INTO categories VALUES (1, 'Electronics');
INSERT INTO categories VALUES (2, 'Books');
INSERT INTO categories VALUES (3, 'Clothing');
INSERT INTO categories VALUES (4, 'Home & Garden');
INSERT INTO categories VALUES (5, 'Sports');

INSERT INTO products VALUES (1, 'Laptop', 1, 999.99);
INSERT INTO products VALUES (2, 'Mouse', 1, 29.99);
INSERT INTO products VALUES (3, 'Python Programming', 2, 45.50);
INSERT INTO products VALUES (4, 'T-Shirt', 3, 19.99);
INSERT INTO products VALUES (5, 'Garden Tools', 4, 89.99);
INSERT INTO products VALUES (6, 'Basketball', 5, 24.99);
INSERT INTO products VALUES (7, 'Keyboard', 1, 79.99);
INSERT INTO products VALUES (8, 'Novel', 2, 14.99);
INSERT INTO products VALUES (9, 'Wireless Headphones', 99, 49.99);
INSERT INTO products VALUES (10, 'Smartwatch', 100, 35.00);
INSERT INTO products VALUES (11, 'Fitness Tracker', 101, 15.50);
INSERT INTO products VALUES (12, 'Refurbished Item', 1, -10.00);

INSERT INTO orders VALUES (1, 1, 2, '2024-01-15');
INSERT INTO orders VALUES (2, 2, 1, '2024-01-16');
INSERT INTO orders VALUES (3, 3, 5, '2024-01-17');
INSERT INTO orders VALUES (4, 4, 3, '2024-01-18');
INSERT INTO orders VALUES (5, 5, 1, '2024-01-19');
INSERT INTO orders VALUES (6, 6, 2, '2024-01-20');
INSERT INTO orders VALUES (7, 7, 1, '2024-01-21');
INSERT INTO orders VALUES (8, 1, 1, '2024-01-22');
INSERT INTO orders VALUES (9, 3, 2, '2024-01-23');
INSERT INTO orders VALUES (10, 5, 4, '2024-01-24');
INSERT INTO orders VALUES (11, 999, 1, '2024-01-25');
INSERT INTO orders VALUES (12, 998, 2, '2024-01-26');
INSERT INTO orders VALUES (13, 997, 1, '2024-01-27');
INSERT INTO orders VALUES (14, 996, 3, '2024-01-28');
