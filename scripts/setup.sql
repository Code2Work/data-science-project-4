-- ============================================================
-- data-science-project-4 · Veritabanı kurulumu
--
-- pgAdmin: bu dosyayı Query Tool'da aç ve TAMAMINI tek seferde
-- çalıştır (F5). Komutları tek tek seçip çalıştırma.
-- Terminal: python scripts/init_db.py
--
-- Tekrar çalıştırmak güvenlidir: tablolar her seferinde silinip
-- baştan kurulur, veriler çoğalmaz.
-- ============================================================

-- Önceki çalıştırmalardan ya da diğer projelerden kalan tabloları sil
DROP TABLE IF EXISTS customers, products, orders CASCADE;

CREATE TABLE customers (
    customer_id SERIAL PRIMARY KEY,
    full_name VARCHAR(100),
    email VARCHAR(100),
    signup_date DATE
);

CREATE TABLE products (
    product_id SERIAL PRIMARY KEY,
    product_name VARCHAR(100),
    price NUMERIC(10,2),
    category VARCHAR(50)
);

CREATE TABLE orders (
    order_id SERIAL PRIMARY KEY,
    customer_id INT REFERENCES customers(customer_id),
    product_id INT REFERENCES products(product_id),
    order_date DATE,
    quantity INT,
    status VARCHAR(20)
);

INSERT INTO customers (full_name, email, signup_date) VALUES
('Ahmet Yılmaz', 'ahmet@example.com', '2022-01-15'),
('Ayşe Demir', 'ayse@example.com', '2022-05-22'),
('Mehmet Kaya', 'mehmet@example.com', '2022-07-30'),
('Fatma Şahin', 'fatma@example.com', '2022-09-18'),
('Zeynep Arslan', 'zeynep@example.com', CURRENT_DATE - 7);

INSERT INTO products (product_name, price, category) VALUES
('Laptop', 15000.00, 'Electronics'),
('Smartphone', 8000.00, 'Electronics'),
('Coffee Machine', 1200.00, 'Home Appliances'),
('Book - SQL Basics', 150.00, 'Books'),
('Headphones', 1000.00, 'Electronics'),
('Desk Lamp', 500.00, 'Home Appliances'),
('Tablet', 5000.00, 'Electronics');

-- Bazı tarihler bugüne göre (CURRENT_DATE) hesaplanır
INSERT INTO orders (customer_id, product_id, order_date, quantity, status) VALUES
(1, 1, '2023-02-10', 1, 'completed'),
(2, 2, '2023-03-12', 2, 'completed'),
(3, 4, '2023-04-05', 1, 'cancelled'),
(4, 3, '2023-05-20', 1, 'completed'),
(2, 1, CURRENT_DATE - 3, 1, 'completed'),
(1, 4, CURRENT_DATE - 45, 1, 'completed'),
(4, 6, CURRENT_DATE - 40, 1, 'completed'),
(4, 6, CURRENT_DATE - 25, 1, 'completed'),
(4, 6, CURRENT_DATE - 12, 1, 'completed'),
(4, 6, CURRENT_DATE - 6, 1, 'completed'),
(4, 6, CURRENT_DATE - 2, 1, 'completed'),
(4, 5, CURRENT_DATE - 1, 1, 'pending');
