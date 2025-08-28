DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS items;
DROP TABLE IF EXISTS orders;

CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT,
    email TEXT,
    registered_at TEXT
);

CREATE TABLE items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    category TEXT,
    price REAL,
    stock INTEGER,
    created_at TEXT
);

CREATE TABLE orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER,
    item_id INTEGER,
    quantity INTEGER,
    total_amount REAL,
    order_date TEXT,
    FOREIGN KEY(customer_id) REFERENCES users(id),
    FOREIGN KEY(item_id) REFERENCES items(id)
);

-- Sample Data
INSERT INTO users (full_name, email, registered_at) VALUES
('Alice', 'alice@example.com', '2023-01-01'),
('Bob', 'bob@example.com', '2023-02-01'),
('Charlie', 'charlie@example.com', '2023-03-01');

INSERT INTO items (name, category, price, stock, created_at) VALUES
('Laptop', 'Electronics', 1200, 10, '2023-01-01'),
('Book A', 'Books', 15, 100, '2023-02-01'),
('Phone', 'Electronics', 800, 15, '2023-03-01');

INSERT INTO orders (customer_id, item_id, quantity, total_amount, order_date) VALUES
(1, 1, 1, 1200, '2023-04-01'),
(2, 2, 2, 30, '2023-04-02'),
(1, 3, 1, 800, '2023-04-03');
